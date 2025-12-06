"""
IntentQ Data Models

Pydantic models for request/response validation and serialization.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal


class IntentRequest(BaseModel):
    """Request model for natural language intent processing."""
    user_input: str = Field(..., description="Natural language command", example="Send 5000 Qubics to JAGG...")


class TransactionResult(BaseModel):
    """Response model for transaction execution results."""
    status: Literal["success", "failed", "simulated"]
    action: str
    target_id: str
    amount: int
    tick: int
    tx_hash: Optional[str] = None
    message: str
    explorer_link: Optional[str] = None


class WalletStatus(BaseModel):
    """Response model for wallet and network status."""
    demo_wallet_balance: int
    demo_wallet_id: str
    current_tick: int
    network: str


class AIIntent(BaseModel):
    """Structured output from the AI intent parser."""
    action: Literal["transfer", "balance", "nostromo_buy", "unknown"]
    target_id: Optional[str] = None
    amount: int = 0
    asset: str = "QUBIC"
    confidence: float = 0.0
