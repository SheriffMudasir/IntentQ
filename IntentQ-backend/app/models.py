"""
IntentQ Data Models

Pydantic models for request/response validation and serialization.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal


class IntentRequest(BaseModel):
    """Request model for natural language intent processing."""
    user_input: str = Field(..., description="Natural language command", example="Send 5000 Qubics to JAGG...")


class ParsedIntent(BaseModel):
    """Response model containing parsed intent from AI."""
    action: Literal["transfer", "balance", "nostromo_buy", "validate_protocol", "launch_protocol", "unknown"]
    target_id: Optional[str] = None
    amount: int = 0
    asset: str = "QUBIC"
    confidence: float = 0.0
    current_tick: int = 0
    nostromo_target: Optional[str] = None
    message: Optional[str] = None
    
    # Track 1: Nostromo Protocol Features
    protocol_type: Optional[Literal["DeFi", "Payments", "Infrastructure", "Experimental"]] = None
    feasibility_score: Optional[int] = None
    suggestions: Optional[str] = None
    token_supply: Optional[int] = None
    protocol_description: Optional[str] = None


class WalletStatus(BaseModel):
    """Response model for wallet and network status."""
    balance: int
    wallet_id: str
    current_tick: int
    network: str
    rpc_url: str


class DiscordWebhookRequest(BaseModel):
    """Request model for Discord webhook proxy."""
    amount: int = Field(..., description="Transaction amount")
    target_id: str = Field(..., description="Target Qubic address")
    tx_hash: str = Field(..., description="Transaction hash")
    is_nostromo: bool = Field(default=False, description="Is Nostromo IPO transaction")
    status: str = Field(default="success", description="Transaction status")


class DiscordWebhookResponse(BaseModel):
    """Response model for Discord webhook proxy."""
    success: bool
    message: str
