# WhatsApp AI Automation Agent 🤖

An open-source web application for sending personalized WhatsApp messages in bulk using the official WhatsApp Cloud API, with optional AI enhancement via Google Gemini.

## 🌟 Features

- **Bulk Messaging**: Upload Excel/CSV contact lists
- **Personalization**: Dynamic placeholders (e.g., `{name}`, `{order_id}`)
- **AI Enhancement**: Optional Gemini AI integration to rewrite/polish messages
- **Media Support**: Send images, PDFs, and videos (up to 100MB)
- **Real-time Logs**: Monitor delivery status and export logs to CSV
- **Secure**: No permanent data storage, token masking

## 🛠️ Prerequisites

- Python 3.9+
- Meta Developer Account (for WhatsApp Cloud API)
- Google Cloud Account (optional, for Gemini AI)

## 🚀 Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI-Calling-Agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   - Copy `.env.example` to `.env`
   - Fill in your credentials:
     ```env
     WHATSAPP_TOKEN=your_meta_access_token
     WHATSAPP_PHONE_ID=your_phone_number_id
     GEMINI_API_KEY=your_gemini_key (optional)
     ```

## 🏃‍♂️ Running the Application

You need to run both the backend (FastAPI) and frontend (Streamlit).

**Terminal 1: Start Backend**
```bash
uvicorn app.api:app --reload --port 8000
```

**Terminal 2: Start Frontend**
```bash
streamlit run app/main.py
```

Open your browser at `http://localhost:8501`

## 📝 Usage Guide

1. **Prepare your Excel file**:
   - Must contain a `phone` column
   - Add other columns for personalization (e.g., `name`, `city`)

2. **Compose Message**:
   - Use placeholders like `{name}` in your text
   - Example: "Hi {name}, your order is ready!"

3. **Enhance (Optional)**:
   - Toggle "Enhance message with Gemini AI" to let AI polish your text for each recipient

4. **Send**:
   - Click "Send Messages" and watch the progress bar
   - Download logs after completion

## ⚠️ Troubleshooting

- **"Missing phone column"**: Ensure your Excel header row contains "phone" (case-insensitive).
- **API Errors**: Check your `WHATSAPP_TOKEN` validity. Meta tokens expire after 24h unless you set up a system user.
- **Media Upload Failed**: Ensure file size is under 100MB and format is supported (JPG, PNG, PDF, MP4).

## 📄 License

MIT License
