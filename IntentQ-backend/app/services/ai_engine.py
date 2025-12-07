"""
AI Intent Parser Service

Parses natural language into structured Qubic transaction intents
using Google Gemini API with fallback to keyword matching.
"""

import os
import json
import re
import logging
from dotenv import load_dotenv

load_dotenv()

# Configure logger for AI engine
logger = logging.getLogger("IntentQ.AI")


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
        except ImportError as e:
            logger.warning(f"google-genai not installed: {e}. Using fallback parser")
        except Exception as e:
            logger.error(f"Gemini initialization FAILED: {type(e).__name__} - {str(e)[:100]}")
    
    def _get_system_prompt(self) -> str:
        """Returns the system prompt for intent parsing."""
        return """
You are a Qubic Blockchain Intent Parser.
Extract transaction details from natural language.

RULES:
1. Qubic IDs are EXACTLY 60 uppercase letters (A-Z only).
2. If ID is invalid or missing, set target_id to null.
3. Amounts are integers (support "k" notation: 5k = 5000, "m" notation: 1m = 1000000).
4. "Nostromo" or "IPO" mentions → action: "nostromo_buy"
5. Balance inquiries → action: "balance"
6. "Validate" or "check" protocol idea → action: "validate_protocol"
7. "Launch" protocol on Nostromo → action: "launch_protocol"

PROTOCOL VALIDATION (Track 1):
- Classify protocol type: "DeFi", "Payments", "Infrastructure", "Experimental"
- Score feasibility (0-100) based on Qubic's deterministic execution
- Provide actionable suggestions for optimization (especially around Qubic's unique features)

PROTOCOL LAUNCH (Track 1):
- Extract token supply from amount mentions
- Set target to Nostromo launchpad
- Identify protocol category for proper wallet routing

OUTPUT FORMAT (JSON only):
{
    "action": "transfer" | "balance" | "nostromo_buy" | "validate_protocol" | "launch_protocol" | "unknown",
    "target_id": "60_CHAR_ID_OR_NULL",
    "amount": INTEGER,
    "asset": "QUBIC",
    "confidence": 0.0_TO_1.0,
    "protocol_type": "DeFi" | "Payments" | "Infrastructure" | "Experimental" | null,
    "feasibility_score": 0-100 | null,
    "suggestions": "STRING" | null,
    "token_supply": INTEGER | null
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
            except Exception as e:
                return self._fallback_parser(user_text)
        
        return self._fallback_parser(user_text)
    
    def _validate_qubic_id(self, target_id: str) -> bool:
        """Validates Qubic ID format (60 uppercase letters A-Z)."""
        if not target_id or len(target_id) != 60:
            return False
        return all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in target_id)
    
    def _fallback_parser(self, user_text: str) -> dict:
        """
        Enhanced keyword-based parser for when AI is unavailable.
        Handles various natural language patterns reliably.
        """
        text = user_text.lower()
        original = user_text  # Keep original for ID extraction
        result = {
            "action": "unknown",
            "target_id": None,
            "amount": 0,
            "asset": "QUBIC",
            "confidence": 0.5
        }
        
        # Protocol launch detection (Track 1) - Check BEFORE nostromo to avoid overlap
        launch_keywords = ["launch", "deploy protocol", "start on nostromo", "launch on nostromo", "deploy on nostromo"]
        if any(kw in text for kw in launch_keywords):
            result["action"] = "launch_protocol"
            result["confidence"] = 0.85
            
            # Extract token supply
            result["amount"] = self._extract_amount(text) or 1000000  # Default 1M
            result["token_supply"] = result["amount"]
            
            # Import Nostromo target ID
            from app.services.qubic_rpc import NOSTROMO_TARGET_ID
            result["nostromo_target"] = NOSTROMO_TARGET_ID
            result["target_id"] = NOSTROMO_TARGET_ID
            
            # Detect protocol type (reuse from validation)
            if any(word in text for word in ["defi", "lending", "dex", "yield"]):
                result["protocol_type"] = "DeFi"
            elif any(word in text for word in ["payment", "rwa", "tokenized"]):
                result["protocol_type"] = "Payments"
            elif any(word in text for word in ["tool", "infrastructure", "middleware"]):
                result["protocol_type"] = "Infrastructure"
            else:
                result["protocol_type"] = "Experimental"
            
            return result
        
        # Nostromo/IPO detection (for standalone IPO investments, not launches)
        nostromo_keywords = ["nostromo", "ipo", "invest in nostromo", "buy nostromo"]
        if any(kw in text for kw in nostromo_keywords):
            result["action"] = "nostromo_buy"
            result["confidence"] = 0.95
            # Extract amount with support for "k" notation
            amount = self._extract_amount(text)
            result["amount"] = amount if amount > 0 else 5000
            return result
        
        # Balance inquiry detection
        balance_keywords = ["balance", "how much", "wallet", "my qubic", "check balance", "show balance"]
        if any(kw in text for kw in balance_keywords):
            result["action"] = "balance"
            result["confidence"] = 0.9
            return result
        
        # Protocol validation detection (Track 1)
        validate_keywords = ["validate", "check idea", "review protocol", "assess", "feasibility", "evaluate"]
        if any(kw in text for kw in validate_keywords):
            result["action"] = "validate_protocol"
            result["confidence"] = 0.75
            
            # Detect protocol type
            if any(word in text for word in ["defi", "lending", "dex", "yield", "swap", "derivatives"]):
                result["protocol_type"] = "DeFi"
            elif any(word in text for word in ["payment", "rwa", "tokenized", "asset"]):
                result["protocol_type"] = "Payments"
            elif any(word in text for word in ["tool", "infrastructure", "middleware", "sdk", "api"]):
                result["protocol_type"] = "Infrastructure"
            else:
                result["protocol_type"] = "Experimental"
            
            # Default feasibility score
            result["feasibility_score"] = 75
            result["suggestions"] = f"Leverage Qubic's deterministic execution for {result['protocol_type']} reliability. Consider tick-based automation for real-time operations."
            
            return result
        
        # Transfer detection
        transfer_keywords = ["send", "transfer", "pay", "give", "move"]
        if any(kw in text for kw in transfer_keywords):
            result["action"] = "transfer"
            result["confidence"] = 0.7
            
            # Extract amount with "k" notation support
            result["amount"] = self._extract_amount(text)
            
            potential_ids = re.findall(r'[A-Z]{60}', original)
            if potential_ids:
                result["target_id"] = potential_ids[0]
                result["confidence"] = 0.95
            else:
                partial_ids = re.findall(r'[A-Z]{50,70}', original)
                if partial_ids:
                    result["confidence"] = 0.4
            
            return result
        
        if "help" in text or "what can" in text or "how to" in text:
            result["action"] = "unknown"
            result["confidence"] = 0.0
            return result
        
        return result
    
    def _extract_amount(self, text: str) -> int:
        """
        Extracts amount from text with support for:
        - Plain numbers: 5000
        - K notation: 5k, 5K -> 5000
        - M notation: 1m, 1M -> 1000000
        """
        text = text.lower()
        
        # Match patterns like "5k", "10K", "1m", "2M"
        k_match = re.search(r'(\d+(?:\.\d+)?)\s*k\b', text)
        if k_match:
            return int(float(k_match.group(1)) * 1000)
        
        m_match = re.search(r'(\d+(?:\.\d+)?)\s*m\b', text)
        if m_match:
            return int(float(m_match.group(1)) * 1000000)
        
        # Plain numbers
        numbers = re.findall(r'\d+', text)
        if numbers:
            return int(numbers[0])
        
        return 0


ai_service_instance = AIService()
