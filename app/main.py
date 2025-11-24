import streamlit as st
import pandas as pd
import requests
import time
import os
from app.config import get_settings

settings = get_settings()
API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="WhatsApp AI Automation Agent",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS for modern UI
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        background-color: #25D366;
        color: white;
        border: none;
        border-radius: 5px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #128C7E;
        color: white;
    }
    .success-msg {
        color: #25D366;
        font-weight: bold;
    }
    .error-msg {
        color: #FF0000;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def mask_token(token):
    if not token or len(token) < 8:
        return "****"
    return f"{token[:4]}****{token[-4:]}"

# Sidebar Configuration
with st.sidebar:
    st.title("⚙️ Configuration")
    st.info(f"WhatsApp Token: {mask_token(settings.WHATSAPP_TOKEN)}")
    st.info(f"Phone ID: {settings.WHATSAPP_PHONE_ID}")
    
    gemini_status = "✅ Configured" if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here" else "❌ Not Configured"
    st.info(f"Gemini AI: {gemini_status}")
    
    st.markdown("---")
    st.markdown("### 📝 Instructions")
    st.markdown("""
    1. Upload Excel/CSV with `phone` column
    2. Write message template with `{placeholders}`
    3. Add optional link or attachment
    4. Enable AI if needed
    5. Send and monitor logs
    """)

# Main Content
st.title("🤖 WhatsApp AI Automation Agent")
st.markdown("Send personalized WhatsApp messages in bulk with AI enhancement.")

# Step 1: Upload Contact List
st.header("1. Upload Contact List")
uploaded_file = st.file_uploader("Upload Excel or CSV file", type=['xlsx', 'csv'])

if uploaded_file:
    # Save file temporarily to send to API
    files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
    try:
        response = requests.post(f"{API_URL}/upload-file", files=files)
        if response.status_code == 200:
            excel_path = response.json()["file_path"]
            st.session_state['excel_path'] = excel_path
            
            # Preview Data
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                
                # Normalize columns
                df.columns = df.columns.str.lower().str.strip()
                
                if 'phone' not in df.columns:
                    st.error("❌ File must contain a 'phone' column!")
                else:
                    st.success(f"✅ Loaded {len(df)} contacts")
                    st.dataframe(df.head())
                    st.session_state['df'] = df
            except Exception as e:
                st.error(f"Error reading file: {e}")
    except Exception as e:
        st.error(f"Could not connect to backend API: {e}")

# Step 2: Compose Message
if 'df' in st.session_state:
    st.header("2. Compose Message")
    
    col1, col2 = st.columns(2)
    
    with col1:
        message_template = st.text_area(
            "Message Template", 
            height=200,
            help="Use {column_name} for placeholders, e.g., Hello {name}!"
        )
        
        link = st.text_input("Link URL (Optional)", placeholder="https://example.com")
        
    with col2:
        st.markdown("### Available Placeholders")
        st.write(list(st.session_state['df'].columns))
        
        st.markdown("### Attachment (Optional)")
        attachment = st.file_uploader("Upload Image/PDF/Video (Max 100MB)", type=['png', 'jpg', 'jpeg', 'pdf', 'mp4'])
        attachment_path = None
        
        if attachment:
            files = {"file": (attachment.name, attachment, attachment.type)}
            try:
                response = requests.post(f"{API_URL}/upload-file", files=files)
                if response.status_code == 200:
                    attachment_path = response.json()["file_path"]
                    st.success("✅ Attachment uploaded")
            except Exception as e:
                st.error(f"Upload failed: {e}")

    # Step 3: AI Enhancement
    st.header("3. AI Enhancement")
    use_ai = st.toggle("✨ Enhance message with Gemini AI", disabled=gemini_status.startswith("❌"))
    
    if use_ai and gemini_status.startswith("❌"):
        st.warning("Please configure GEMINI_API_KEY in .env to use this feature")

    # Preview
    st.header("4. Preview")
    if message_template:
        try:
            # Simple local preview logic matching backend
            first_row = st.session_state['df'].iloc[0].to_dict()
            preview_msg = message_template
            import re
            placeholders = re.findall(r'\{([^}]+)\}', message_template)
            
            for p in placeholders:
                val = first_row.get(p.lower(), f"{{MISSING: {p}}}")
                preview_msg = preview_msg.replace(f"{{{p}}}", str(val))
            
            if link:
                preview_msg += f"\n\n{link}"
                
            st.info(f"**Preview for {first_row.get('name', 'First Contact')}:**\n\n{preview_msg}")
        except Exception as e:
            st.error(f"Preview error: {e}")

    # Step 4: Send Messages
    if st.button("🚀 Send Messages"):
        if not message_template:
            st.error("Please enter a message template")
        else:
            payload = {
                "excel_path": st.session_state['excel_path'],
                "message_template": message_template,
                "link": link,
                "attachment_path": attachment_path,
                "use_ai": use_ai
            }
            
            try:
                response = requests.post(f"{API_URL}/send-messages", json=payload)
                if response.status_code == 200:
                    st.success("Message sending started! Monitor logs below.")
                    st.session_state['sending'] = True
                else:
                    st.error(f"Failed to start: {response.text}")
            except Exception as e:
                st.error(f"Connection error: {e}")

    # Logs Section
    st.header("📋 Delivery Logs")
    log_placeholder = st.empty()
    
    # Auto-refresh logs if sending
    if st.session_state.get('sending', False):
        for _ in range(100): # Poll for some time
            try:
                response = requests.get(f"{API_URL}/logs")
                if response.status_code == 200:
                    logs = response.json()
                    if logs:
                        df_logs = pd.DataFrame(logs)
                        log_placeholder.dataframe(df_logs, use_container_width=True)
                        
                        # Stop polling if all processed (simple heuristic: count matches)
                        if len(logs) >= len(st.session_state['df']):
                            st.session_state['sending'] = False
                            st.success("✅ All messages processed!")
                            break
            except:
                pass
            time.sleep(2)
            
    # Manual Refresh & Export
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Refresh Logs"):
            try:
                response = requests.get(f"{API_URL}/logs")
                if response.status_code == 200:
                    logs = response.json()
                    if logs:
                        log_placeholder.dataframe(pd.DataFrame(logs), use_container_width=True)
                    else:
                        st.info("No logs yet")
            except Exception as e:
                st.error(f"Error fetching logs: {e}")
                
    with col_b:
        try:
            response = requests.get(f"{API_URL}/export-logs")
            if response.status_code == 200:
                csv_data = response.json().get("csv")
                if csv_data:
                    st.download_button(
                        label="📥 Download Logs CSV",
                        data=csv_data,
                        file_name="whatsapp_logs.csv",
                        mime="text/csv"
                    )
        except:
            pass
