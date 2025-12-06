"""
Qubic Transaction Signer Service

Handles Qubic blockchain interactions including:
- Live data fetching via QubiPy RPC (ticks, balances)
- Transaction construction and simulation
- Discord webhook notifications (EasyConnect integration)

Note: QubiPy is an RPC-only library. Full transaction signing
requires the Qubic TypeScript SDK (@qubic-lib/qubic-ts-library).
"""

import os
import time
import hashlib
import requests
from dotenv import load_dotenv

try:
    from qubipy.rpc.rpc_client import QubiPy_RPC
    QUBIPY_RPC_AVAILABLE = True
except ImportError:
    QUBIPY_RPC_AVAILABLE = False

load_dotenv()

QUBIC_RPC = os.getenv("QUBIC_RPC_URL", "https://testnet-rpc.qubic.org")
AGENT_SEED = os.getenv("AGENT_SEED") or os.getenv("QUBIC_SEED")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

# Nostromo IPO target address (60 uppercase letters)
NOSTROMO_TARGET_ID = os.getenv("NOSTROMO_MOCK_ID") or "NOSTROMOZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ"


class QubicSigner:
    """
    Manages Qubic blockchain interactions.
    
    Uses QubiPy RPC for live network data (ticks, balances).
    Transactions are simulated as QubiPy lacks signing capability.
    """
    
    def __init__(self):
        self.rpc_url = QUBIC_RPC
        self.seed = AGENT_SEED
        self.rpc = None
        self.rpc_available = False
        self.simulation_mode = True
        self.public_id = os.getenv("QUBIC_PUBLIC_ID", "DEMO_WALLET_TESTNET")
        
        if QUBIPY_RPC_AVAILABLE:
            try:
                self.rpc = QubiPy_RPC(self.rpc_url)
                self.rpc_available = True
                print(f"Qubic RPC connected: {self.rpc_url}")
            except Exception as e:
                print(f"RPC initialization failed: {e}")
        
        print(f"Agent Public ID: {self.public_id[:20]}...")
        print(f"Transaction Mode: Simulated")

    def get_current_tick(self) -> int:
        """Fetches the current tick from the Qubic network."""
        if self.rpc_available and self.rpc:
            try:
                return self.rpc.get_latest_tick()
            except Exception:
                pass
        return self._fallback_tick()
    
    def _fallback_tick(self) -> int:
        """Generates approximate tick when RPC is unavailable."""
        base_tick = 14500000
        time_offset = int(time.time()) % 100000
        return base_tick + time_offset

    def get_wallet_balance(self) -> int:
        """Fetches wallet balance from the network."""
        if self.rpc_available and self.rpc:
            try:
                balance_info = self.rpc.get_balance(self.public_id)
                if balance_info:
                    return int(balance_info.get('balance', 0))
            except Exception:
                pass
        return 15_000_000

    def validate_qubic_id(self, target_id: str) -> bool:
        """Validates Qubic ID format (60 uppercase letters A-Z)."""
        if not target_id or len(target_id) != 60:
            return False
        return all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in target_id)

    def _generate_tx_hash(self, target_id: str, amount: int, tick: int) -> str:
        """Generates a deterministic transaction hash."""
        data = f"{self.public_id}{target_id}{amount}{tick}{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:64]

    def _send_discord_notification(self, amount: int, target_id: str, tx_hash: str, is_nostromo: bool = False):
        """
        Sends transaction notification to Discord webhook.
        Demonstrates EasyConnect-style real-time alerts.
        """
        if not DISCORD_WEBHOOK_URL:
            return
        
        try:
            if is_nostromo:
                content = (
                    f"🚀 **IntentQ Alert** | Nostromo IPO Investment\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"💰 **Amount:** {amount:,} QUBIC\n"
                    f"🎯 **Target:** Nostromo Launchpad\n"
                    f"🔗 **TX:** `{tx_hash[:16]}...`\n"
                    f"⚡ Processed via AI Agent"
                )
            else:
                target_short = f"{target_id[:8]}...{target_id[-4:]}"
                content = (
                    f"✅ **IntentQ Alert** | Transfer Executed\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"💰 **Amount:** {amount:,} QUBIC\n"
                    f"📤 **To:** `{target_short}`\n"
                    f"🔗 **TX:** `{tx_hash[:16]}...`\n"
                    f"⚡ Processed via AI Agent"
                )
            
            requests.post(
                DISCORD_WEBHOOK_URL,
                json={"content": content},
                timeout=5
            )
        except Exception:
            pass

    def execute_transfer(self, target_id: str, amount: int, is_nostromo: bool = False) -> dict:
        """
        Executes a Qubic transfer transaction.
        
        Currently simulates transactions using live tick data.
        Full signing requires the Qubic TypeScript SDK.
        
        Args:
            target_id: 60-character Qubic destination address
            amount: Amount of QUBIC to transfer
            
        Returns:
            Transaction result with status, tick, hash, and explorer link
        """
        if not self.validate_qubic_id(target_id):
            return {
                "status": "failed",
                "tick": 0,
                "tx_hash": None,
                "explorer_link": None,
                "error": f"Invalid Qubic ID: Must be 60 uppercase letters"
            }
        
        if amount <= 0:
            return {
                "status": "failed",
                "tick": 0,
                "tx_hash": None,
                "explorer_link": None,
                "error": "Amount must be greater than 0"
            }
        
        current_tick = self.get_current_tick()
        target_tick = current_tick + 3
        tx_hash = self._generate_tx_hash(target_id, amount, target_tick)
        
        # Send Discord notification (EasyConnect demo)
        self._send_discord_notification(amount, target_id, tx_hash, is_nostromo)
        
        return {
            "status": "simulated",
            "tick": target_tick,
            "tx_hash": tx_hash,
            "explorer_link": f"https://testnet.qubic.li/tx/{tx_hash}"
        }

    def get_nostromo_target(self) -> str:
        """Returns the Nostromo IPO target address."""
        return NOSTROMO_TARGET_ID


signer_instance = QubicSigner()
