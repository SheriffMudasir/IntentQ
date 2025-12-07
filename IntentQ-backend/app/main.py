"""
IntentQ Backend API

FastAPI application serving as the AI parsing layer for IntentQ.
Handles natural language intent parsing via Gemini AI, live Qubic network data,
and Discord webhook proxy for EasyConnect integration.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from collections import deque
from datetime import datetime
import os
import time
import logging
from dotenv import load_dotenv

from app.models import (
    IntentRequest,
    ParsedIntent,
    WalletStatus,
    DiscordWebhookRequest,
    DiscordWebhookResponse
)
from app.services.qubic_rpc import qubic_rpc, NOSTROMO_TARGET_ID
from app.services.discord_webhook import discord_webhook
from app.services.ai_engine import AIService

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("IntentQ")

ai_brain = AIService()
tx_history = deque(maxlen=50)
rate_limit_tracker = {}
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_MAX = 120

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("IntentQ AI Brain Starting...")
    logger.info(f"AI: {'Gemini' if ai_brain._initialized else 'Fallback'}")
    
    if discord_webhook.enabled:
        discord_webhook.send_system_alert(
            "IntentQ Online",
            "AI Brain backend is now online and ready to process transactions.",
            "success"
        )
    
    yield
    logger.info("IntentQ AI Brain Shutting Down...")


app = FastAPI(
    title="IntentQ AI Brain",
    description="Natural Language to Qubic Intent Parser",
    version="2.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    current_time = time.time()
    
    if client_ip in rate_limit_tracker:
        rate_limit_tracker[client_ip] = [
            t for t in rate_limit_tracker[client_ip] 
            if current_time - t < RATE_LIMIT_WINDOW
        ]
    else:
        rate_limit_tracker[client_ip] = []
    
    if len(rate_limit_tracker[client_ip]) >= RATE_LIMIT_MAX:
        return JSONResponse(
            status_code=429,
            content={"error": "Rate limit exceeded", "retry_after": RATE_LIMIT_WINDOW}
        )
    
    rate_limit_tracker[client_ip].append(current_time)
    response = await call_next(request)
    return response


@app.get("/")
def health_check():
    tick = qubic_rpc.get_current_tick()
    rpc_healthy = qubic_rpc.is_rpc_healthy()
    explorer_url = os.getenv("QUBIC_EXPLORER_URL", "https://testnet.qubic.org")
    return {
        "status": "online",
        "service": "IntentQ AI Brain",
        "version": "2.2.0",
        "network": "Qubic Testnet",
        "current_tick": tick,
        "target_tick": tick + 5,
        "ai_mode": "gemini" if ai_brain._initialized else "fallback",
        "discord_enabled": discord_webhook.enabled,
        "rpc_healthy": rpc_healthy,
        "rpc_mode": "live" if rpc_healthy else "fallback",
        "explorer_url": explorer_url,
        "tracks": ["Track 1: Nostromo", "Track 2: EasyConnect"]
    }


@app.get("/api/status")
def get_status():
    balance_data = qubic_rpc.get_wallet_balance()
    rpc_healthy = qubic_rpc.is_rpc_healthy()
    return {
        "balance": balance_data.get("balance", 0),
        "wallet_id": qubic_rpc.public_id,
        "current_tick": qubic_rpc.get_current_tick(),
        "network": "Qubic Testnet",
        "rpc_url": qubic_rpc.rpc_url,
        "rpc_healthy": rpc_healthy,
        "rpc_mode": "live" if rpc_healthy else "demo"
    }


@app.get("/api/tick")
def get_tick():
    tick = qubic_rpc.get_current_tick()
    rpc_healthy = qubic_rpc.is_rpc_healthy()
    return {
        "tick": tick,
        "target_tick": tick + 5,
        "network": "Qubic Testnet",
        "rpc_healthy": rpc_healthy,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/api/parse", response_model=ParsedIntent)
async def parse_intent(request: IntentRequest):
    input_text = request.user_input
    logger.info(f"PARSE: '{input_text}'")
    
    if not input_text or len(input_text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Empty input provided")
    
    ai_response = ai_brain.parse_intent(input_text)
    
    action = ai_response.get("action", "unknown")
    target_id = ai_response.get("target_id")
    amount = ai_response.get("amount", 0)
    confidence = ai_response.get("confidence", 0)
    current_tick = qubic_rpc.get_current_tick()
    
    if action == "unknown":
        return {
            "action": "unknown",
            "target_id": None,
            "amount": 0,
            "asset": "QUBIC",
            "confidence": confidence,
            "current_tick": current_tick,
            "nostromo_target": None,
            "message": "Could not understand. Try: 'Send 1000 Qubic to [ADDRESS]' or 'Buy Nostromo IPO'"
        }
    
    if action == "balance":
        balance_data = qubic_rpc.get_wallet_balance()
        balance = balance_data.get("balance", 0)
        return {
            "action": "balance",
            "target_id": qubic_rpc.public_id,
            "amount": balance,
            "asset": "QUBIC",
            "confidence": confidence,
            "current_tick": current_tick,
            "nostromo_target": None,
            "message": f"Balance: {balance:,} QUBIC"
        }
    
    if action == "validate_protocol":
        protocol_type = ai_response.get("protocol_type", "DeFi")
        feasibility_score = ai_response.get("feasibility_score", 75)
        suggestions = ai_response.get("suggestions", "Consider Qubic's deterministic execution for reliability")
        return {
            "action": "validate_protocol",
            "target_id": None,
            "amount": 0,
            "asset": "QUBIC",
            "confidence": confidence,
            "current_tick": current_tick,
            "nostromo_target": None,
            "protocol_type": protocol_type,
            "feasibility_score": feasibility_score,
            "suggestions": suggestions,
            "message": f"{protocol_type} Protocol Validation: {feasibility_score}% Feasibility"
        }
    
    if action == "launch_protocol":
        protocol_type = ai_response.get("protocol_type", "DeFi")
        token_supply = ai_response.get("token_supply") or ai_response.get("amount", 1000000)
        return {
            "action": "launch_protocol",
            "target_id": NOSTROMO_TARGET_ID,
            "amount": token_supply,
            "asset": "QUBIC",
            "confidence": confidence,
            "current_tick": current_tick,
            "nostromo_target": NOSTROMO_TARGET_ID,
            "protocol_type": protocol_type,
            "token_supply": token_supply,
            "message": f"Launch {protocol_type} Protocol: {token_supply:,} tokens on Nostromo"
        }
    
    if action == "nostromo_buy":
        if amount == 0:
            amount = 5000
        
        return {
            "action": "nostromo_buy",
            "target_id": NOSTROMO_TARGET_ID,
            "amount": amount,
            "asset": "QUBIC",
            "confidence": confidence,
            "current_tick": current_tick,
            "nostromo_target": NOSTROMO_TARGET_ID,
            "message": f"Nostromo IPO: Invest {amount:,} QUBIC"
        }
    
    if action == "transfer":
        if not target_id:
            return {
                "action": "transfer",
                "target_id": None,
                "amount": amount,
                "asset": "QUBIC",
                "confidence": confidence,
                "current_tick": current_tick,
                "nostromo_target": None,
                "message": "Transfer requires a 60-character Qubic address"
            }
        
        if not qubic_rpc.validate_qubic_id(target_id):
            return {
                "action": "transfer",
                "target_id": target_id,
                "amount": amount,
                "asset": "QUBIC",
                "confidence": 0.3,
                "current_tick": current_tick,
                "nostromo_target": None,
                "message": f"Invalid address: must be 60 uppercase letters (got {len(target_id)})"
            }
        
        if amount <= 0:
            return {
                "action": "transfer",
                "target_id": target_id,
                "amount": 0,
                "asset": "QUBIC",
                "confidence": confidence,
                "current_tick": current_tick,
                "nostromo_target": None,
                "message": "Please specify an amount to transfer"
            }
        
        return {
            "action": "transfer",
            "target_id": target_id,
            "amount": amount,
            "asset": "QUBIC",
            "confidence": confidence,
            "current_tick": current_tick,
            "nostromo_target": None,
            "message": f"Transfer {amount:,} QUBIC to {target_id[:8]}...{target_id[-4:]}"
        }
    
    # Fallback
    return {
        "action": "unknown",
        "target_id": None,
        "amount": 0,
        "asset": "QUBIC",
        "confidence": 0,
        "current_tick": current_tick,
        "nostromo_target": None,
        "message": "Unable to process request"
    }


@app.post("/api/webhook/discord", response_model=DiscordWebhookResponse)
async def send_discord_notification(request: DiscordWebhookRequest):
    """
    Secure proxy for sending Discord notifications (EasyConnect Track).
    
    Called by frontend AFTER successful transaction to trigger
    EasyConnect-style real-time alerts. Webhook URL stays server-side.
    """
    tx_history.append({
        "amount": request.amount,
        "target_id": request.target_id,
        "tx_hash": request.tx_hash,
        "is_nostromo": request.is_nostromo,
        "status": request.status,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    success = discord_webhook.send_transaction_alert(
        amount=request.amount,
        target_id=request.target_id,
        tx_hash=request.tx_hash,
        is_nostromo=request.is_nostromo,
        status=request.status
    )
    
    return {"success": success, "message": "Notification sent to Discord" if success else "Failed to send notification"}


@app.post("/api/webhook/error")
async def send_error_notification(error_type: str, message: str, details: str = None):
    """
    Sends an error notification to Discord.
    Used by frontend when transaction fails.
    """
    success = discord_webhook.send_error_alert(
        error_type=error_type,
        message=message,
        details=details
    )
    
    return {"success": success, "message": "Error notification sent" if success else "Failed to send"}


@app.get("/api/explorer/{tx_hash}")
def get_explorer_link(tx_hash: str):
    """
    Generates Testnet Explorer URL for a transaction hash.
    Frontend can use this to create "View on Explorer" links.
    """
    base_url = os.getenv("QUBIC_EXPLORER_URL", "https://testnet.qubic.org")
    if tx_hash and len(tx_hash) > 10:
        explorer_url = f"{base_url}/explorer/tx/{tx_hash}"
    else:
        explorer_url = base_url
    
    return {
        "tx_hash": tx_hash,
        "explorer_url": explorer_url,
        "network": "Qubic Testnet"
    }


@app.get("/api/history")
def get_transaction_history(limit: int = 10):
    """
    Returns recent transaction history (in-memory).
    Useful for demo purposes to show activity feed.
    """
    history = list(tx_history)[-limit:]
    history.reverse()  # Most recent first
    return {
        "transactions": history,
        "count": len(history),
        "total": len(tx_history)
    }


@app.get("/api/validate/{address}")
def validate_address(address: str):
    """Validates a Qubic address format."""
    is_valid = qubic_rpc.validate_qubic_id(address)
    return {
        "address": address,
        "valid": is_valid,
        "length": len(address),
        "message": "Valid Qubic address" if is_valid else f"Invalid: need 60 uppercase letters, got {len(address)}"
    }


@app.get("/api/nostromo")
def get_nostromo_info():
    """Returns Nostromo IPO target information (Track 1)."""
    return {
        "name": "Nostromo Launchpad",
        "target_id": NOSTROMO_TARGET_ID,
        "default_amount": 5000,
        "track": "Track 1: Qubic Tooling",
        "description": "Qubic's premier token launchpad - AI-powered natural language investment"
    }


@app.get("/api/info")
def get_api_info():
    """Returns API information for frontend integration."""
    return {
        "name": "IntentQ AI Brain",
        "version": "2.1.0",
        "description": "Natural Language to Qubic Intent Parser",
        "endpoints": {
            "parse": "POST /api/parse - Parse NL to intent JSON",
            "status": "GET /api/status - Wallet and network status",
            "tick": "GET /api/tick - Current network tick",
            "discord": "POST /api/webhook/discord - Send Discord notification",
            "explorer": "GET /api/explorer/{hash} - Get explorer URL",
            "history": "GET /api/history - Recent transactions",
            "validate": "GET /api/validate/{address} - Validate address",
            "nostromo": "GET /api/nostromo - Nostromo IPO info"
        },
        "tracks": {
            "track1": "Qubic Tooling (Nostromo Integration)",
            "track2": "EasyConnect (Discord Webhooks)"
        },
        "architecture": "Hybrid Python (AI) + TypeScript (Signing)"
    }


@app.post("/api/chat")
async def legacy_chat(request: IntentRequest):
    """
    Legacy endpoint for backwards compatibility.
    Redirects to /api/parse.
    """
    return await parse_intent(request)


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
