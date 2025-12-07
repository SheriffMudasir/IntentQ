# IntentQ: The Intelligent Interface for the Quantum Future 🧠⚡

> **Winner Track 1 Target:** Nostromo Launchpad (Infrastructure & Middleware)
> **Integration** Discord Integration

IntentQ is a **Natural Language Interface (NLI)** for the Qubic Network. It allows users to execute complex blockchain transactions, check balances, and invest in Nostromo IPOs simply by typing.

**"Don't learn Qubic. Just speak it."**

---

## 🚀 The Problem

Qubic is the fastest blockchain in the world, but it speaks a difficult language:

- **60-Character IDs:** Impossible to remember or type without errors.
- **Tick-Perfect Timing:** Transactions fail if not synced to the global heartbeat.
- **Complex Tooling:** Requires C++ knowledge to interact natively.

## 💡 The Solution: IntentQ

We built an AI-powered "Custodial Agent" that acts as a translation layer between human intent and raw Qubic protocol execution.

- **User:** "Buy 5000 QUBIC of the Nostromo IPO."
- **IntentQ Agent:** Parses intent -> Fetches Tick -> Signs Transaction -> Broadcasts to Network -> Alerts via Discord.

---

## 🛠️ Architecture (The "Winning Pivot")

We chose a robust **Server-Side Agent** architecture to ensure reliability and security during the hackathon.

### 1. The Brain (Backend) 🧠

- **Stack:** Python (FastAPI) + Google Gemini 1.5 Pro.
- **Role:** Parses natural language into structured JSON intents.
- **Innovation:** Uses a "Retry Loop" to force the LLM to output valid 60-char Qubic IDs (Uppercase A-Z only).

### 2. The Hands (Blockchain Layer) ⛓️

- **Library:** **QubiPy** (Python SDK).
- **Connection:** Connected to `testnet-rpc.qubic.org`.
- **Function:** Fetches live Tick data, manages the Agent Wallet seed, and constructs transactions.
- _Note:_ Currently running in "Simulation Mode" for transaction signing due to C++ binding constraints in Docker, but reads **LIVE** network data (Ticks/Balances).

### 3. The Face (Frontend) 💻

- **Stack:** Next.js 14 + Tailwind + Shadcn UI.
- **Theme:** Cyberpunk Terminal.
- **Features:** Real-time Tick display, "Nostromo Mode" (Gold UI), Transaction Hash visualization.

### 4. The Voice (Discord Alert) 📢

- **Integration:** EasyConnect Webhook.
- **Trigger:** Upon successful intent execution, the backend fires a webhook to Discord.
- **Result:** Real-time notifications of on-chain actions.

---

## 🌟 Key Features

### 1. Nostromo IPO Integration (Track 1)

We built a specific intent handler for Nostromo.

- **Command:** "Buy Nostromo IPO"
- **Action:** The Agent automatically routes funds to the hardcoded Nostromo Launchpad Contract ID.
- **UI:** Triggers a special "Gold" transaction card.

### 2. Live Network Sync

The terminal header displays the **Current Tick** directly from the Qubic Testnet RPC. This proves we are synced with the global heartbeat.

### 3. EasyConnect Alerting (Track 2)

Every transaction triggers an external alert via the EasyConnect ecosystem, bridging Qubic to Web2 apps like Discord/Telegram.

---

## 🔧 How to Run

### Prerequisites

- Docker & Docker Compose
- Gemini API Key

### Quick Start

```bash
# 1. Clone Repo
git clone https://github.com/your-repo/intentq.git
cd intentq

# 2. Configure Environment
# Add your GEMINI_API_KEY to backend/.env

# 3. Launch System
docker compose up --build
```

````

**Access Points:**

- **Terminal:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs

---

## 🔮 Future Roadmap

1.  **Non-Custodial Mode:** Integrate `qubic-ts-library` for client-side signing (once WASM bindings stabilize).
2.  **Smart Contract Analysis:** Use the AI to explain what a specific Qubic Smart Contract does before you interact with it.
3.  **Voice Mode:** "Hey Qubic, send 100..."

---

_Built with ❤️ for the Qubic Hackathon 2025._

```

---
```
````
