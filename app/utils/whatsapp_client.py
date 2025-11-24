import requests
import json
import time
import os
from typing import Optional, Dict, Any
from app.config import get_settings

settings = get_settings()

class WhatsAppClient:
    def __init__(self):
        self.token = settings.WHATSAPP_TOKEN
        self.phone_id = settings.WHATSAPP_PHONE_ID
        self.base_url = f"https://graph.facebook.com/v18.0/{self.phone_id}"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
    def _handle_rate_limit(self):
        """Simple rate limiting sleep."""
        time.sleep(settings.MESSAGE_RATE_LIMIT_SECONDS)

    def send_text_message(self, phone: str, message: str, preview_url: bool = True) -> Dict[str, Any]:
        """
        Send a text message.
        """
        self._handle_rate_limit()
        
        url = f"{self.base_url}/messages"
        
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": phone,
            "type": "text",
            "text": {
                "preview_url": preview_url,
                "body": message
            }
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            error_msg = str(e)
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    error_msg = error_data.get('error', {}).get('message', str(e))
                except:
                    pass
            return {"success": False, "error": error_msg}

    def upload_media(self, file_path: str) -> Optional[str]:
        """
        Upload media to WhatsApp Cloud API and return media ID.
        """
        url = f"{self.base_url}/media"
        
        # Determine MIME type based on extension
        ext = os.path.splitext(file_path)[1].lower()
        mime_type = "application/octet-stream"
        if ext in ['.jpg', '.jpeg']: mime_type = "image/jpeg"
        elif ext == '.png': mime_type = "image/png"
        elif ext == '.pdf': mime_type = "application/pdf"
        elif ext == '.mp4': mime_type = "video/mp4"
        
        files = {
            'file': (os.path.basename(file_path), open(file_path, 'rb'), mime_type)
        }
        
        data = {
            'messaging_product': 'whatsapp'
        }
        
        # Remove Content-Type header for multipart upload (requests handles it)
        upload_headers = {k: v for k, v in self.headers.items() if k != 'Content-Type'}
        
        try:
            response = requests.post(url, headers=upload_headers, files=files, data=data)
            response.raise_for_status()
            return response.json().get('id')
        except Exception as e:
            print(f"Media upload failed: {e}")
            return None

    def send_media_message(self, phone: str, message: str, media_id: str, media_type: str) -> Dict[str, Any]:
        """
        Send a media message (image, document, video) using media ID.
        """
        self._handle_rate_limit()
        
        url = f"{self.base_url}/messages"
        
        # Map generic types to WhatsApp types
        wa_type = media_type
        if media_type not in ['image', 'document', 'video']:
            # Default fallback logic
            wa_type = 'document' 
            
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": phone,
            "type": wa_type,
            wa_type: {
                "id": media_id,
                "caption": message
            }
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            error_msg = str(e)
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    error_msg = error_data.get('error', {}).get('message', str(e))
                except:
                    pass
            return {"success": False, "error": error_msg}
