# IntentQ Backend

AI-powered natural language interface for Qubic blockchain transactions.

## Overview

IntentQ translates natural language commands into Qubic blockchain operations using Google Gemini AI. The system connects to the Qubic testnet for live network data.

## Features

- **Natural Language Processing** - Gemini AI parses user intents
- **Live Network Data** - Real-time tick and balance queries via QubiPy RPC
- **Transaction Simulation** - Demonstrates transaction flow with live tick data
- **RESTful API** - FastAPI-based endpoints for frontend integration

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Run the server
python -m app.main
```

## Docker Deployment

```bash
docker compose up --build
```

## API Reference

| Endpoint      | Method | Description                     |
| ------------- | ------ | ------------------------------- |
| `/`           | GET    | Health check and network status |
| `/api/status` | GET    | Wallet balance and tick info    |
| `/api/chat`   | POST   | Process natural language intent |

### Example Request

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"user_input": "Send 1000 Qubic to ABCD..."}'
```

## Configuration

| Variable         | Description        |
| ---------------- | ------------------ |
| `GEMINI_API_KEY` | Google AI API key  |
| `AGENT_SEED`     | Qubic wallet seed  |
| `QUBIC_RPC_URL`  | Qubic RPC endpoint |

## Architecture

```
User Input → Gemini AI Parser → Intent Validation → Qubic Signer → Response
```

## Tech Stack

- **FastAPI** - Web framework
- **Google Gemini** - Natural language understanding
- **QubiPy** - Qubic RPC client
- **Docker** - Containerization

## License

MIT License
