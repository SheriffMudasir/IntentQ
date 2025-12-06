"""
IntentQ Backend API

FastAPI application that connects natural language processing with Qubic
blockchain operations. Serves as the core backend for the IntentQ system.

Author: IntentQ Team
Version: 1.0.0
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
import logging
from dotenv import load_dotenv

from app.models import IntentRequest, TransactionResult, WalletStatus
from app.services.signer import QubicSigner, NOSTROMO_TARGET_ID
from app.services.ai_engine import AIService

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("IntentQ")

# Initialize services
signer = QubicSigner()
ai_brain = AIService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manages application startup and shutdown lifecycle."""
    print("IntentQ Backend Starting...")
    print(f"RPC Endpoint: {os.getenv('QUBIC_RPC_URL', 'https://testnet-rpc.qubic.org')}")
    print(f"AI Engine: {'Gemini' if ai_brain._initialized else 'Fallback'}")
    yield
    print("IntentQ Backend Shutting Down...")


app = FastAPI(
    title="IntentQ API",
    description="Qubic Blockchain AI Agent - Natural Language to Blockchain Transactions",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    """Returns current service status and network information."""
    return {
        "status": "online",
        "service": "IntentQ API",
        "network": "Qubic Testnet",
        "current_tick": signer.get_current_tick(),
        "ai_mode": "gemini" if ai_brain._initialized else "fallback"
    }


@app.get("/api/status", response_model=WalletStatus)
def get_status():
    """Returns wallet status and network information."""
    return {
        "demo_wallet_balance": signer.get_wallet_balance(),
        "demo_wallet_id": signer.public_id or "NOT_CONFIGURED",
        "current_tick": signer.get_current_tick(),
        "network": "Qubic Testnet"
    }


@app.post("/api/chat", response_model=TransactionResult)
async def process_intent(request: IntentRequest):
    """
    Processes natural language commands and executes blockchain transactions.
    
    Workflow:
        1. Parse user intent using AI (Gemini or fallback)
        2. Validate extracted parameters
        3. Execute transaction via QubicSigner
        4. Send Discord notification (EasyConnect demo)
        5. Return result with transaction details
    """
    input_text = request.user_input
    logger.info(f"INPUT: '{input_text}'")
    
    if not input_text or len(input_text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Empty input provided")
    
    # Parse intent using AI engine
    ai_response = ai_brain.parse_intent(input_text)
    logger.info(f"AI RESPONSE: {ai_response}")
    
    action = ai_response.get("action", "unknown")
    target_id = ai_response.get("target_id")
    amount = ai_response.get("amount", 0)
    
    logger.info(f"PARSED: action={action}, target_id={target_id}, amount={amount}")
    
    # Handle unknown actions
    if action == "unknown":
        logger.warning(f"Unknown action for input: {input_text}")
        raise HTTPException(
            status_code=400,
            detail="Could not understand your intent. Try: 'Send 1000 Qubic to [ADDRESS]' or 'Buy Nostromo IPO'"
        )
    
    # Handle balance inquiry
    if action == "balance":
        balance = signer.get_wallet_balance()
        logger.info(f"Balance query: {balance:,} QUBIC")
        return {
            "status": "success",
            "action": "balance",
            "target_id": signer.public_id or "DEMO_WALLET",
            "amount": balance,
            "tick": signer.get_current_tick(),
            "tx_hash": None,
            "message": f"Your balance: {balance:,} QUBIC",
            "explorer_link": None
        }
    
    # Handle Nostromo IPO purchase (Track 1 special handling)
    is_nostromo = action == "nostromo_buy"
    if is_nostromo:
        target_id = NOSTROMO_TARGET_ID
        if amount == 0:
            amount = 5000
        logger.info(f"NOSTROMO detected! target={target_id[:20]}..., amount={amount}")
    
    # Validate transfer parameters (only for regular transfers, not Nostromo)
    if action == "transfer":
        if not target_id:
            logger.warning("Transfer missing target_id")
            raise HTTPException(
                status_code=400,
                detail="Transfer requires a target address. Please provide a 60-character Qubic ID."
            )
        
        if amount <= 0:
            logger.warning(f"Transfer invalid amount: {amount}")
            raise HTTPException(
                status_code=400,
                detail="Transfer requires a positive amount. Example: 'Send 1000 Qubic to [ADDRESS]'"
            )
    
    # Execute transaction (for both transfer and nostromo_buy)
    logger.info(f"Executing transfer: target={target_id}, amount={amount}, nostromo={is_nostromo}")
    result = signer.execute_transfer(target_id, amount, is_nostromo=is_nostromo)
    logger.info(f"Transfer result: {result}")
    
    if result.get("status") == "failed":
        logger.error(f"Transfer failed: {result.get('error')}")
        raise HTTPException(
            status_code=400,
            detail=result.get("error", "Transaction failed")
        )
    
    # Build response
    status = result.get("status", "simulated")
    tx_hash = result.get("tx_hash")
    tick = result.get("tick", 0)
    
    target_short = f"{target_id[:4]}...{target_id[-4:]}" if target_id else "Unknown"
    if is_nostromo:
        message = f"Nostromo IPO: {amount:,} QUBIC invested successfully!"
    else:
        message = f"Sent {amount:,} QUBIC to {target_short}"
    
    return {
        "status": status,
        "action": action,
        "target_id": target_id,
        "amount": amount,
        "tick": tick,
        "tx_hash": tx_hash,
        "message": message,
        "explorer_link": result.get("explorer_link")
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
