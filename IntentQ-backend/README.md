# IntentQ Backend - AI Brain

> **Natural Language → Qubic Blockchain** powered by AI

[![Version](https://img.shields.io/badge/version-2.1.0-blue.svg)](https://github.com/intentq)
[![Python](https://img.shields.io/badge/python-3.10+-green.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-teal.svg)](https://fastapi.tiangolo.com)
[![Qubic](https://img.shields.io/badge/Qubic-Testnet-gold.svg)](https://qubic.org)

---

## 🎯 Hackathon Tracks

| Track       | Feature                              | Status         |
| ----------- | ------------------------------------ | -------------- |
| **Track 1** | Qubic Tooling (Nostromo Integration) | ✅ Implemented |
| **Track 2** | EasyConnect (Discord Webhooks)       | ✅ Implemented |

---

## 🏗️ Architecture

IntentQ uses a **hybrid Python + TypeScript architecture** to overcome SDK limitations:

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER                                     │
│                    "Send 5k Qubic to..."                        │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    NEXT.JS FRONTEND                              │
│              (React UI + API Routes)                             │
└─────────────────────────┬───────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        ▼                 │                 ▼
┌───────────────┐         │         ┌───────────────┐
│  PYTHON API   │◄────────┘────────►│  NEXT.JS API  │
│  (AI Brain)   │                   │  (Signer)     │
│               │                   │               │
│ • NLP Parsing │                   │ • qubic-ts-   │
│ • Intent JSON │                   │   library     │
│ • Tick/Balance│                   │ • Real Signing│
│ • Discord     │                   │ • Broadcast   │
│   Webhook     │                   │               │
└───────────────┘                   └───────────────┘
        │                                   │
        │           ┌───────────┐           │
        └──────────►│  DISCORD  │◄──────────┘
                    │  WEBHOOK  │
                    └───────────┘
                          │
                          ▼
              ┌─────────────────────┐
              │   QUBIC TESTNET     │
              │   RPC Network       │
              └─────────────────────┘
```

### Why Hybrid Architecture?

| Component           | Language   | Reason                                                                      |
| ------------------- | ---------- | --------------------------------------------------------------------------- |
| AI Parsing          | Python     | Google Gemini SDK, rapid NLP development                                    |
| Transaction Signing | TypeScript | Official `@qubic-lib/qubic-ts-library` is the only SDK with signing support |
| Discord Webhooks    | Python     | Secure server-side proxy, keeps URL hidden                                  |

---

## 🚀 Quick Start

### Docker (Recommended)

```bash
docker compose up --build
```

### Manual Setup

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run server
python -m app.main
```

---

## 📡 API Endpoints

### Core Endpoints

| Endpoint      | Method | Description                            |
| ------------- | ------ | -------------------------------------- |
| `/`           | GET    | Health check + network status          |
| `/api/parse`  | POST   | **Main endpoint** - Parse NL to intent |
| `/api/status` | GET    | Wallet balance and network info        |
| `/api/tick`   | GET    | Current tick + target tick             |

### EasyConnect (Track 2)

| Endpoint               | Method | Description                       |
| ---------------------- | ------ | --------------------------------- |
| `/api/webhook/discord` | POST   | Send transaction alert to Discord |
| `/api/webhook/error`   | POST   | Send error alert to Discord       |

### Utilities

| Endpoint                  | Method | Description                        |
| ------------------------- | ------ | ---------------------------------- |
| `/api/explorer/{hash}`    | GET    | Get Testnet Explorer URL           |
| `/api/history`            | GET    | Recent transaction history         |
| `/api/validate/{address}` | GET    | Validate Qubic address format      |
| `/api/nostromo`           | GET    | Nostromo IPO target info (Track 1) |
| `/api/info`               | GET    | API documentation                  |

---

## 🔧 API Usage Examples

### 1. Parse Intent (Main Endpoint)

```bash
curl -X POST http://localhost:8000/api/parse \
  -H "Content-Type: application/json" \
  -d '{"user_input": "Send 5k QUBIC to BZBQFLLBNCXEMGLOBHUVFTLUPLVCPQUASSILFABOFFBCADQSSUPNWLZBQEXK"}'
```

**Response:**

```json
{
  "action": "transfer",
  "target_id": "BZBQFLLBNCXEMGLOBHUVFTLUPLVCPQUASSILFABOFFBCADQSSUPNWLZBQEXK",
  "amount": 5000,
  "asset": "QUBIC",
  "confidence": 0.95,
  "current_tick": 14539666,
  "nostromo_target": null,
  "message": "Transfer 5,000 QUBIC to BZBQFLLB...BQEXK"
}
```

### 2. Nostromo IPO (Track 1)

```bash
curl -X POST http://localhost:8000/api/parse \
  -H "Content-Type: application/json" \
  -d '{"user_input": "Buy 10k Nostromo IPO"}'
```

**Response:**

```json
{
  "action": "nostromo_buy",
  "target_id": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
  "amount": 10000,
  "asset": "QUBIC",
  "confidence": 0.95,
  "current_tick": 14539666,
  "nostromo_target": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
  "message": "Nostromo IPO: Invest 10,000 QUBIC"
}
```

### 3. Discord Notification (Track 2)

```bash
curl -X POST http://localhost:8000/api/webhook/discord \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 5000,
    "target_id": "BZBQFLLBNCXEMGLOBHUVFTLUPLVCPQUASSILFABOFFBCADQSSUPNWLZBQEXK",
    "tx_hash": "abc123def456...",
    "is_nostromo": false,
    "status": "success"
  }'
```

---

## 🎨 Discord Webhook Embeds

### Normal Transfer

![Transfer Embed](https://i.imgur.com/placeholder1.png)

- ✅ Green color scheme
- Amount, recipient, status
- Explorer link

### Nostromo IPO

![Nostromo Embed](https://i.imgur.com/placeholder2.png)

- 🚀 Gold color scheme (Track 1 branding)
- Nostromo Launchpad identification
- Track 1 & 2 footer

---

## 📁 Project Structure

```
IntentQ-backend/
├── app/
│   ├── main.py              # FastAPI application (all endpoints)
│   ├── models.py            # Pydantic request/response models
│   └── services/
│       ├── ai_engine.py     # Gemini AI intent parser
│       ├── qubic_rpc.py     # Direct RPC for tick/balance
│       └── discord_webhook.py  # EasyConnect integration
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env
└── README.md
```

---

## ⚙️ Configuration

| Variable              | Description                     | Default                         |
| --------------------- | ------------------------------- | ------------------------------- |
| `GEMINI_API_KEY`      | Google AI API key               | Required                        |
| `GEMINI_MODEL`        | Model name                      | `gemini-1.5-flash`              |
| `AGENT_SEED`          | Qubic wallet seed               | Required                        |
| `QUBIC_RPC_URL`       | Qubic RPC endpoint              | `https://testnet-rpc.qubic.org` |
| `DISCORD_WEBHOOK_URL` | Discord webhook for EasyConnect | Optional                        |

---

## 🛡️ Rate Limiting

Built-in protection against spam:

- **30 requests** per **60 seconds** per IP
- Returns `429 Too Many Requests` when exceeded

---

## 🔗 Frontend Integration Flow

```javascript
// 1. Parse intent (Python Backend)
const parseResponse = await fetch("/api/parse", {
  method: "POST",
  body: JSON.stringify({ user_input: "Send 5k to BZBQ..." }),
});
const intent = await parseResponse.json();

// 2. Sign and broadcast (Next.js TypeScript)
const signResponse = await fetch("/api/sign", {
  method: "POST",
  body: JSON.stringify({
    targetId: intent.target_id,
    amount: intent.amount,
    tick: intent.current_tick + 5,
  }),
});
const txResult = await signResponse.json();

// 3. Notify Discord (Python Backend)
await fetch("/api/webhook/discord", {
  method: "POST",
  body: JSON.stringify({
    amount: intent.amount,
    target_id: intent.target_id,
    tx_hash: txResult.txHash,
    is_nostromo: intent.action === "nostromo_buy",
    status: "success",
  }),
});
```

---

## 📊 Tech Stack

| Technology    | Version   | Purpose             |
| ------------- | --------- | ------------------- |
| Python        | 3.10+     | Backend runtime     |
| FastAPI       | 0.109+    | Web framework       |
| Google Gemini | 1.5 Flash | NLP intent parsing  |
| Pydantic      | 2.0+      | Data validation     |
| Requests      | 2.31+     | HTTP client for RPC |
| Docker        | 24+       | Containerization    |

---

## 🏆 Hackathon Features

### Track 1: Qubic Tooling (Nostromo)

- ✅ Natural language IPO investment
- ✅ Hardcoded Nostromo target ID
- ✅ Gold-themed Discord embeds
- ✅ "k" notation support (5k = 5000)

### Track 2: EasyConnect

- ✅ Real-time Discord notifications
- ✅ Transaction success/failure alerts
- ✅ Explorer links in embeds
- ✅ System status notifications

### General Features

- ✅ Live Qubic Testnet integration
- ✅ AI-powered intent parsing
- ✅ Rate limiting for spam protection
- ✅ Transaction history endpoint
- ✅ Address validation
- ✅ Comprehensive API documentation

---

## 📝 License

MIT License - Built for the Qubic Hackathon 2024

---

## 👥 Team

**IntentQ** - Making Qubic accessible through natural language

---

_Backend Team Report: See `BACKEND_REPORT.md` for detailed implementation notes._
