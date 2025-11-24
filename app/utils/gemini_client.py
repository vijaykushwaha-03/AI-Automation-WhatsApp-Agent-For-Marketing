import google.generativeai as genai
from app.config import get_settings
from typing import Dict, Any

settings = get_settings()

class GeminiClient:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.is_configured = bool(self.api_key and self.api_key != "your_gemini_api_key_here")
        
        if self.is_configured:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            
    def is_available(self) -> bool:
        return self.is_configured

    def enhance_message(self, base_message: str, contact_data: Dict[str, Any]) -> str:
        """
        Enhance the message using Gemini AI.
        """
        if not self.is_available():
            return base_message
            
        try:
            # Construct context string from contact data
            context_str = ", ".join([f"{k}: {v}" for k, v in contact_data.items() if k != 'phone'])
            name = contact_data.get('name', 'Valued Customer')
            
            prompt = f"""
            You are a professional WhatsApp communication assistant.
            Enhance and personalize the following message:

            Base Message: "{base_message}"
            Receiver Name: {name}
            Additional Context: {context_str}

            Requirements:
            - Keep it short and conversational
            - Maintain the core meaning
            - Use a friendly tone
            - Avoid excessive emojis (max 2-3)
            - Ensure it's appropriate for WhatsApp
            - Do NOT include any introductory text like "Here is the message:", just the message itself.

            Return only the enhanced message.
            """
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"Gemini enhancement failed: {e}")
            # Fallback to original message on error
            return base_message
