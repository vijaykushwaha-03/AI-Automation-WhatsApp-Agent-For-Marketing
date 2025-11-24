from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
import shutil
import pandas as pd
from app.config import get_settings
from app.utils.excel_processor import load_excel, validate_excel, extract_placeholders, validate_columns
from app.utils.phone_validator import clean_phone_number
from app.utils.whatsapp_client import WhatsAppClient
from app.utils.gemini_client import GeminiClient
from app.utils.logger import logger

settings = get_settings()
app = FastAPI(title="WhatsApp AI Automation Agent API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MessageRequest(BaseModel):
    excel_path: str
    message_template: str
    link: Optional[str] = None
    attachment_path: Optional[str] = None
    use_ai: bool = False

@app.post("/upload-file")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a file to temporary storage.
    """
    try:
        file_path = os.path.join(settings.TEMP_FILE_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"file_path": file_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def process_messages(request: MessageRequest):
    """
    Background task to process and send messages.
    """
    logger.clear_logs()
    
    try:
        # Load Excel
        with open(request.excel_path, "rb") as f:
            content = f.read()
        df = load_excel(content, request.excel_path)
        
        # Initialize clients
        wa_client = WhatsAppClient()
        gemini_client = GeminiClient()
        
        # Upload media if exists
        media_id = None
        media_type = None
        if request.attachment_path:
            media_id = wa_client.upload_media(request.attachment_path)
            if not media_id:
                logger.add_log("System", "", "", "Failed", "Could not upload media attachment")
                return
                
            # Determine media type
            ext = os.path.splitext(request.attachment_path)[1].lower()
            if ext in ['.jpg', '.jpeg', '.png']: media_type = 'image'
            elif ext in ['.pdf']: media_type = 'document'
            elif ext in ['.mp4']: media_type = 'video'
            else: media_type = 'document'

        # Process each contact
        for index, row in df.iterrows():
            try:
                # 1. Validate Phone
                raw_phone = str(row.get('phone', ''))
                phone, is_valid, error = clean_phone_number(raw_phone, settings.DEFAULT_COUNTRY_CODE)
                
                if not is_valid:
                    logger.add_log(row.get('name', 'Unknown'), raw_phone, "", "Failed", error)
                    continue
                    
                # 2. Prepare Message
                contact_data = row.to_dict()
                
                # Replace placeholders
                base_message = request.message_template
                placeholders = extract_placeholders(base_message)
                for p in placeholders:
                    val = contact_data.get(p.lower(), "")
                    base_message = base_message.replace(f"{{{p}}}", str(val))
                
                # Append Link if provided
                final_message = base_message
                if request.link:
                    final_message += f"\n\n{request.link}"
                
                # 3. AI Enhancement
                if request.use_ai and gemini_client.is_available():
                    final_message = gemini_client.enhance_message(final_message, contact_data)
                
                # 4. Send Message
                if media_id:
                    result = wa_client.send_media_message(phone, final_message, media_id, media_type)
                else:
                    result = wa_client.send_text_message(phone, final_message)
                    
                # 5. Log Result
                name = row.get('name', 'Unknown')
                if result['success']:
                    logger.add_log(name, phone, final_message, "Success")
                else:
                    logger.add_log(name, phone, final_message, "Failed", result.get('error', 'Unknown API error'))
                    
            except Exception as e:
                logger.add_log(row.get('name', 'Unknown'), row.get('phone', ''), "", "Failed", str(e))
                
    except Exception as e:
        logger.add_log("System", "", "", "Failed", f"Critical error: {str(e)}")
    finally:
        # Cleanup temp files
        if os.path.exists(request.excel_path):
            os.remove(request.excel_path)
        if request.attachment_path and os.path.exists(request.attachment_path):
            os.remove(request.attachment_path)

@app.post("/send-messages")
async def send_messages(request: MessageRequest, background_tasks: BackgroundTasks):
    """
    Start message sending process in background.
    """
    background_tasks.add_task(process_messages, request)
    return {"message": "Message sending started"}

@app.get("/logs")
async def get_logs():
    """
    Get current logs.
    """
    return logger.get_logs()

@app.get("/export-logs")
async def export_logs():
    """
    Export logs to CSV.
    """
    df = logger.get_logs_df()
    csv = df.to_csv(index=False)
    return {"csv": csv}
