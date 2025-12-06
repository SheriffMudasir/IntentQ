"""
AI Intent Parser Service

Parses natural language into structured Qubic transaction intents
using Google Gemini API with fallback to keyword matching.
"""

import os
import json
import re
from dotenv import load_dotenv

load_dotenv()


class AIService:
    """
    Natural language intent parser using Google Gemini.
    
    Capabilities:
        - JSON-structured output for reliable parsing
        - Automatic retry for invalid Qubic ID formats
        - Keyword-based fallback when API is unavailable
    """
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.client = None
        self.config = None
        self._initialized = False
        
        if self.api_key and self.api_key != "your_gemini_key_here":
            self._initialize_client()
    
    def _initialize_client(self):
        """Initializes the Gemini client."""
        try:
            from google import genai
            from google.genai import types
            
            self.client = genai.Client(api_key=self.api_key)
            self.config = types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1
            )
            self._initialized = True
            print("Gemini AI Service initialized")
        except ImportError:
            print("google-genai not installed, using fallback parser")
        except Exception as e:
            print(f"Gemini initialization failed: {e}")
    
    def _get_system_prompt(self) -> str:
        """Returns the system prompt for intent parsing."""
        return """
You are a Qubic Blockchain Intent Parser.
Extract transaction details from natural language.

RULES:
1. Qubic IDs are EXACTLY 60 uppercase letters (A-Z only).
2. If ID is invalid or missing, set target_id to null.
3. Amounts are integers (support "k" notation: 5k = 5000).
4. "Nostromo" or "IPO" mentions → action: "nostromo_buy"
5. Balance inquiries → action: "balance"

OUTPUT FORMAT (JSON only):
{
    "action": "transfer" | "balance" | "nostromo_buy" | "unknown",
    "target_id": "60_CHAR_ID_OR_NULL",
    "amount": INTEGER,
    "asset": "QUBIC",
    "confidence": 0.0_TO_1.0
}
"""

    def parse_intent(self, user_text: str, max_retries: int = 2) -> dict:
        """
        Parses natural language into a structured transaction intent.
        
        Args:
            user_text: User's natural language input
            max_retries: Retry attempts for invalid ID correction
            
        Returns:
            Dictionary with action, target_id, amount, asset, confidence
        """
        if not self._initialized:
            return self._fallback_parser(user_text)
        
        attempt = 0
        last_error = None
        
        while attempt <= max_retries:
            try:
                if attempt == 0:
                    prompt = user_text
                else:
                    prompt = f"""
Previous attempt failed: {last_error}
target_id MUST be exactly 60 uppercase letters (A-Z) or null.
Original request: {user_text}
"""
                
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=[self._get_system_prompt(), prompt],
                    config=self.config
                )
                
                result = json.loads(response.text)
                
                target_id = result.get("target_id")
                if target_id and not self._validate_qubic_id(target_id):
                    last_error = f"Invalid ID: '{target_id}' ({len(target_id)} chars, need 60)"
                    attempt += 1
                    continue
                
                return result
                
            except json.JSONDecodeError as e:
                last_error = str(e)
                attempt += 1
            except Exception:
                return self._fallback_parser(user_text)
        
        return self._fallback_parser(user_text)
    
    def _validate_qubic_id(self, target_id: str) -> bool:
        """Validates Qubic ID format (60 uppercase letters A-Z)."""
        if not target_id or len(target_id) != 60:
            return False
        return all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in target_id)
    
    def _fallback_parser(self, user_text: str) -> dict:
        """
        Keyword-based parser for when AI is unavailable.
        Ensures the system remains functional without API access.
        """
        text = user_text.lower()
        result = {
            "action": "unknown",
            "target_id": None,
            "amount": 0,
            "asset": "QUBIC",
            "confidence": 0.5
        }
        
        # Nostromo/IPO detection
        if "nostromo" in text or "ipo" in text:
            result["action"] = "nostromo_buy"
            result["confidence"] = 0.9
            numbers = re.findall(r'\d+', text)
            result["amount"] = int(numbers[0]) if numbers else 5000
            return result
        
        # Balance inquiry detection
        if "balance" in text or "how much" in text or "wallet" in text:
            result["action"] = "balance"
            result["confidence"] = 0.8
            return result
        
        # Transfer detection
        if any(word in text for word in ["send", "transfer", "pay", "give"]):
            result["action"] = "transfer"
            result["confidence"] = 0.7
            
            numbers = re.findall(r'\d+', text)
            if numbers:
                result["amount"] = int(numbers[0])
            
            potential_ids = re.findall(r'[A-Z]{60}', user_text)
            if potential_ids:
                result["target_id"] = potential_ids[0]
                result["confidence"] = 0.9
            
            return result
        
        return result


ai_service_instance = AIService()
