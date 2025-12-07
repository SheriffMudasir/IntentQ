"""
Qubic RPC Service

Handles read-only Qubic blockchain interactions:
- Fetching current tick from network (with caching)
- Querying wallet balances (with caching)
- ID validation

Note: Transaction signing is handled by the frontend using
@qubic-lib/qubic-ts-library for real blockchain transactions.
"""

import os
import time
import logging
import requests
from dotenv import load_dotenv

load_dotenv()

# Configure logger for RPC service
logger = logging.getLogger("IntentQ.RPC")

QUBIC_RPC_URL = os.getenv("QUBIC_RPC_URL", "https://testnet-rpc.qubic.org")

# Nostromo IPO target address (60 uppercase letters)
NOSTROMO_TARGET_ID = os.getenv("NOSTROMO_TARGET_ID", "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA")

# Demo balance for hackathon (when RPC is down)
DEMO_BALANCE = int(os.getenv("DEMO_BALANCE", "1000000000"))


class QubicRPC:
    """
    Read-only Qubic RPC client with caching.
    Provides live network data for the AI agent.
    
    Features:
    - Tick caching (5s TTL) to reduce RPC spam
    - Balance caching (10s TTL) 
    - Automatic fallback when RPC is down
    - Reduced logging noise in fallback mode
    """
    
    # Cache settings
    TICK_CACHE_TTL = 5  # seconds
    BALANCE_CACHE_TTL = 10  # seconds
    
    def __init__(self):
        self.rpc_url = QUBIC_RPC_URL
        self.public_id = os.getenv("QUBIC_PUBLIC_ID", "BZBQFLLBNCXEMGLOBHUVFTLUPLVCPQUASSILFABOFFBCADQSSUPNWLZBQEXK")
        
        # Cache state
        self._tick_cache = None
        self._tick_cache_time = 0
        self._balance_cache = {}
        self._balance_cache_time = {}
        
        # RPC health tracking
        self._rpc_healthy = True
        self._rpc_fail_count = 0
        self._last_rpc_error_log = 0

    def get_current_tick(self) -> int:
        """
        Fetches the current tick from the Qubic network via direct RPC.
        Uses caching to reduce RPC calls.
        """
        current_time = time.time()
        
        # Return cached tick if still valid
        if self._tick_cache and (current_time - self._tick_cache_time) < self.TICK_CACHE_TTL:
            return self._tick_cache
        
        # Try to fetch from RPC
        url = f"{self.rpc_url}/v1/tick-info"
        try:
            response = requests.get(url, timeout=5)
            if response.ok:
                data = response.json()
                tick = data.get("tickInfo", {}).get("tick", 0)
                if tick > 0:
                    # Update cache
                    self._tick_cache = tick
                    self._tick_cache_time = current_time
                    
                    if not self._rpc_healthy:
                        self._rpc_healthy = True
                        self._rpc_fail_count = 0
                    
                    return tick
            
            # RPC returned error status
            self._handle_rpc_failure(f"HTTP {response.status_code}")
            
        except requests.exceptions.Timeout:
            self._handle_rpc_failure("Timeout")
        except requests.exceptions.ConnectionError:
            self._handle_rpc_failure("Connection failed")
        except Exception as e:
            self._handle_rpc_failure(f"{type(e).__name__}")
        
        # Return fallback tick
        return self._fallback_tick()
    
    def _handle_rpc_failure(self, reason: str):
        """Handles RPC failures with reduced log spam."""
        self._rpc_fail_count += 1
        self._rpc_healthy = False
    
    def is_rpc_healthy(self) -> bool:
        """Returns current RPC health status."""
        return self._rpc_healthy
    
    def _fallback_tick(self) -> int:
        """Generates approximate tick when RPC is unavailable."""
        # Use cached tick if available, otherwise generate from time
        if self._tick_cache:
            # Estimate tick progression (~1 tick per second)
            elapsed = int(time.time() - self._tick_cache_time)
            return self._tick_cache + elapsed
        
        # No cache available - generate from base
        base_tick = 14550000
        time_offset = int(time.time()) % 100000
        return base_tick + time_offset

    def get_wallet_balance(self, address: str = None) -> dict:
        """
        Fetches wallet balance from the network.
        Uses caching to reduce RPC calls.
        """
        target = address or self.public_id
        current_time = time.time()
        
        # Return cached balance if still valid
        if target in self._balance_cache:
            cache_age = current_time - self._balance_cache_time.get(target, 0)
            if cache_age < self.BALANCE_CACHE_TTL:
                return self._balance_cache[target]
        
        # If RPC is known to be down, skip the request
        if not self._rpc_healthy:
            return self._get_demo_balance()
        
        url = f"{self.rpc_url}/v1/balances/{target}"
        try:
            response = requests.get(url, timeout=3)
            if response.ok:
                data = response.json()
                balance_data = data.get("balance", {})
                result = {
                    "balance": int(balance_data.get("balance", 0)),
                    "validForTick": balance_data.get("validForTick", 0),
                    "latestIncomingTransferTick": balance_data.get("latestIncomingTransferTick", 0),
                    "latestOutgoingTransferTick": balance_data.get("latestOutgoingTransferTick", 0)
                }
                
                # Update cache
                self._balance_cache[target] = result
                self._balance_cache_time[target] = current_time
                
                return result
            
            # RPC returned error - use demo balance
            self._handle_rpc_failure(f"Balance HTTP {response.status_code}")
            
        except Exception as e:
            self._handle_rpc_failure(f"Balance {type(e).__name__}")
        
        return self._get_demo_balance()
    
    def _get_demo_balance(self) -> dict:
        """Returns demo balance for hackathon when RPC is down."""
        return {
            "balance": DEMO_BALANCE,
            "validForTick": self._fallback_tick(),
            "latestIncomingTransferTick": 0,
            "latestOutgoingTransferTick": 0
        }

    @staticmethod
    def validate_qubic_id(target_id: str) -> bool:
        """Validates Qubic ID format (60 uppercase letters A-Z)."""
        if not target_id:
            return False
        if len(target_id) != 60:
            return False
        return all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in target_id)

    @staticmethod
    def get_nostromo_target() -> str:
        """Returns the Nostromo IPO target address."""
        return NOSTROMO_TARGET_ID


# Singleton instance
qubic_rpc = QubicRPC()
