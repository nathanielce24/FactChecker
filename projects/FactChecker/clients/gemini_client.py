from google import genai
import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

class GeminiClient:
    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        """
        Initialize the Gemini client with API key and model name.
        """
        self.api_key = api_key or os.getenv("GEMENI_API_KEY")
        self.model_name = model_name or os.getenv("MODEL_NAME")
        if not self.api_key:
            raise ValueError("API key must be provided")
        if not self.model_name:
            raise ValueError("Model name must be provided")
        
        self.client = genai.Client(api_key=self.api_key)

    def get_model_response(self, content: str, model_name: Optional[str] = None):
        """
        Generate a response from the model for the given content.
        """
        if not content:
            raise ValueError("Content must be provided")
        try:
            response = self.client.models.generate_content(
                model=model_name or self.model_name,
                contents=content,
            )
        except Exception as e:
            raise Exception(f"Error generating model response: {e}")
        return response




  