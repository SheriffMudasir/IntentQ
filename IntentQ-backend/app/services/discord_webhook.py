"""
Discord Webhook Service (EasyConnect Integration)

Secure proxy for sending notifications to Discord.
Implements the EasyConnect track requirement for real-time alerts.

Features:
- Transaction success/failure alerts
- Nostromo IPO special formatting
- Explorer links integration
- Error notifications

Author: IntentQ Backend Team
"""

import os
import logging
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Configure logger for Discord webhook service
logger = logging.getLogger("IntentQ.Discord")

# Load from environment variables
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
QUBIC_EXPLORER_URL = os.getenv("QUBIC_EXPLORER_URL", "https://testnet.qubic.org")
DISCORD_AVATAR_URL = os.getenv("DISCORD_AVATAR_URL", "https://i.imgur.com/gFHBoZA.png")


class DiscordWebhook:
    """
    Secure Discord webhook proxy for EasyConnect integration.
    Keeps webhook URL server-side, exposes only the send method.
    
    Notification Types:
    - Transaction success (green embed)
    - Nostromo IPO (gold embed)
    - Transaction pending (yellow embed)
    - Transaction failed (red embed)
    - System alerts (blue embed)
    """
    
    # Color palette
    COLOR_SUCCESS = 0x10B981  # Green
    COLOR_GOLD = 0xFFD700     # Gold (Nostromo)
    COLOR_PENDING = 0xF59E0B  # Yellow
    COLOR_ERROR = 0xEF4444    # Red
    COLOR_INFO = 0x3B82F6     # Blue

    def __init__(self):
        self.webhook_url = DISCORD_WEBHOOK_URL
        self.enabled = bool(self.webhook_url)
        self.explorer_url = QUBIC_EXPLORER_URL
        self.avatar_url = DISCORD_AVATAR_URL
        if not self.enabled:
            logger.warning("Discord webhook disabled (DISCORD_WEBHOOK_URL not set)")

    def _get_explorer_link(self, tx_hash: str) -> str:
        """Generates Testnet Explorer URL for a transaction."""
        if tx_hash and tx_hash != "N/A" and len(tx_hash) > 10:
            return f"{self.explorer_url}/explorer/tx/{tx_hash}"
        return self.explorer_url

    def _get_status_emoji(self, status: str) -> str:
        """Returns appropriate emoji for transaction status."""
        emojis = {
            "success": "✅",
            "pending": "⏳",
            "failed": "❌",
            "broadcasting": "📡"
        }
        return emojis.get(status.lower(), "📊")

    def send_transaction_alert(
        self,
        amount: int,
        target_id: str,
        tx_hash: str,
        is_nostromo: bool = False,
        status: str = "success"
    ) -> bool:
        """
        Sends a transaction notification to Discord (EasyConnect).
        
        Args:
            amount: Transaction amount in QUBIC
            target_id: Destination address
            tx_hash: Transaction hash from real signing
            is_nostromo: Whether this is a Nostromo IPO transaction
            status: Transaction status (success, pending, failed)
        
        Returns:
            True if notification sent successfully
        """
        if not self.enabled:
            return False

        try:
            target_short = f"{target_id[:8]}...{target_id[-4:]}" if target_id and len(target_id) >= 12 else (target_id or "Unknown")
            tx_short = f"{tx_hash[:16]}..." if tx_hash and len(tx_hash) > 16 else (tx_hash or "N/A")
            explorer_link = self._get_explorer_link(tx_hash)
            status_emoji = self._get_status_emoji(status)
            timestamp = datetime.utcnow().isoformat()

            if is_nostromo:
                embed = {
                    "title": "🚀 Nostromo IPO Investment",
                    "description": "**IntentQ AI Agent** executed Nostromo Launchpad investment via natural language!",
                    "color": self.COLOR_GOLD,
                    "fields": [
                        {"name": "💰 Amount", "value": f"**{amount:,}** QUBIC", "inline": True},
                        {"name": "🎯 Target", "value": "Nostromo Launchpad", "inline": True},
                        {"name": f"{status_emoji} Status", "value": f"**{status.upper()}**", "inline": True},
                        {"name": "🔗 Transaction Hash", "value": f"`{tx_short}`", "inline": False},
                        {"name": "🌐 Explorer", "value": f"[View on Testnet Explorer]({explorer_link})", "inline": False}
                    ],
                    "thumbnail": {"url": DISCORD_AVATAR_URL},
                    "footer": {"text": "IntentQ • EasyConnect Integration • Track 1 & 2"},
                    "timestamp": timestamp
                }
            else:
                color = self.COLOR_SUCCESS if status == "success" else (self.COLOR_PENDING if status == "pending" else self.COLOR_ERROR)
                embed = {
                    "title": f"{status_emoji} QUBIC Transfer {'Executed' if status == 'success' else status.title()}",
                    "description": "**IntentQ AI Agent** processed QUBIC transfer via natural language command.",
                    "color": color,
                    "fields": [
                        {"name": "💰 Amount", "value": f"**{amount:,}** QUBIC", "inline": True},
                        {"name": "📤 Recipient", "value": f"`{target_short}`", "inline": True},
                        {"name": f"{status_emoji} Status", "value": f"**{status.upper()}**", "inline": True},
                        {"name": "🔗 Transaction Hash", "value": f"`{tx_short}`", "inline": False},
                        {"name": "🌐 Explorer", "value": f"[View on Testnet Explorer]({explorer_link})", "inline": False}
                    ],
                    "footer": {"text": "IntentQ • EasyConnect Integration"},
                    "timestamp": timestamp
                }

            response = requests.post(
                self.webhook_url,
                json={
                    "username": "IntentQ Agent",
                    "avatar_url": DISCORD_AVATAR_URL,
                    "embeds": [embed]
                },
                timeout=5
            )
            success = response.status_code in [200, 204]
            if not success:
                logger.error(f"Discord webhook failed: HTTP {response.status_code}")
            return success

        except requests.exceptions.Timeout:
            logger.error("Discord webhook TIMEOUT: request exceeded 5s")
            return False
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Discord webhook CONNECTION ERROR: {type(e).__name__}")
            return False
        except Exception as e:
            logger.exception(f"Discord webhook UNEXPECTED ERROR: {type(e).__name__}")
            return False

    def send_custom_message(self, content: str) -> bool:
        """Sends a custom text message to Discord."""
        if not self.enabled:
            return False

        try:
            response = requests.post(
                self.webhook_url,
                json={
                    "username": "IntentQ Agent",
                    "content": content
                },
                timeout=5
            )
            success = response.status_code in [200, 204]
            if not success:
                logger.error(f"Custom message failed: HTTP {response.status_code}")
            return success
        except Exception as e:
            logger.exception(f"Discord custom message error: {type(e).__name__}")
            return False

    def send_error_alert(self, error_type: str, message: str, details: str = None) -> bool:
        """
        Sends an error notification to Discord.
        
        Args:
            error_type: Type of error (e.g., "Transaction Failed", "RPC Error")
            message: Error message
            details: Optional additional details
        """
        if not self.enabled:
            return False

        try:
            fields = [
                {"name": "⚠️ Error Type", "value": error_type, "inline": True},
                {"name": "📝 Message", "value": message, "inline": False}
            ]
            if details:
                fields.append({"name": "🔍 Details", "value": f"```{details[:500]}```", "inline": False})

            embed = {
                "title": "❌ IntentQ Error Alert",
                "description": "An error occurred while processing a transaction.",
                "color": self.COLOR_ERROR,
                "fields": fields,
                "footer": {"text": "IntentQ • Error Monitoring"},
                "timestamp": datetime.utcnow().isoformat()
            }

            response = requests.post(
                self.webhook_url,
                json={
                    "username": "IntentQ Agent",
                    "embeds": [embed]
                },
                timeout=5
            )
            success = response.status_code in [200, 204]
            if not success:
                logger.error(f"Error alert failed: HTTP {response.status_code}")
            return success
        except Exception as e:
            logger.exception(f"Discord error alert FAILED: {type(e).__name__}")
            return False

    def send_system_alert(self, title: str, message: str, alert_type: str = "info") -> bool:
        """
        Sends a system notification (startup, sync, etc.).
        
        Args:
            title: Alert title
            message: Alert message
            alert_type: info, success, warning
        """
        if not self.enabled:
            return False

        colors = {
            "info": self.COLOR_INFO,
            "success": self.COLOR_SUCCESS,
            "warning": self.COLOR_PENDING
        }

        try:
            embed = {
                "title": f"🤖 {title}",
                "description": message,
                "color": colors.get(alert_type, self.COLOR_INFO),
                "footer": {"text": "IntentQ • System"},
                "timestamp": datetime.utcnow().isoformat()
            }

            response = requests.post(
                self.webhook_url,
                json={
                    "username": "IntentQ Agent",
                    "embeds": [embed]
                },
                timeout=5
            )
            success = response.status_code in [200, 204]
            if not success:
                logger.error(f"System alert failed: HTTP {response.status_code}")
            return success
        except Exception as e:
            logger.exception(f"Discord system alert FAILED: {type(e).__name__}")
            return False


# Singleton instance
discord_webhook = DiscordWebhook()
