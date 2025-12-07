# IntentQ Frontend - Technical Report

> **Natural Language Interface for Qubic Blockchain**  
> Qubic Hackathon 2025 | Track 1: Nostromo Launchpad

---

## 📋 Executive Summary

IntentQ Frontend is a **cyberpunk-themed terminal interface** built with Next.js 15 that enables users to interact with the Qubic blockchain using natural language commands. Instead of complex wallet interfaces and cryptographic addresses, users simply type commands like "Send 5000 QUBIC to..." or "Buy Nostromo IPO" and the system handles parsing, signing, and broadcasting.

**Key Innovation**: Hybrid Python/TypeScript architecture where Python handles AI parsing (Gemini 1.5 Pro) and TypeScript handles transaction signing (@qubic-lib/qubic-ts-library), solving the QubiPy C++ binding issues that plague most Qubic implementations.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INTERFACE                                  │
│                         (Next.js 15 + React 19)                             │
│                                                                              │
│   ┌─────────────────┐    ┌─────────────────────────────────────────────┐   │
│   │   Landing Page  │    │              Terminal Interface              │   │
│   │   (app/page.tsx)│    │         (app/terminal/page.tsx)             │   │
│   │                 │    │                                              │   │
│   │  • Hero Section │    │  • Message History (ScrollArea)             │   │
│   │  • Feature Cards│    │  • Transaction Cards (Styled by Action)     │   │
│   │  • CTAs         │    │  • Loading Phases (Qubic Heartbeat Sync)    │   │
│   │                 │    │  • Status Bar (Tick, Balance, Network)      │   │
│   └─────────────────┘    └─────────────────────────────────────────────┘   │
│                                       │                                      │
│                                       ▼                                      │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                        API CLIENT (lib/api.ts)                       │   │
│   │                                                                       │   │
│   │   sendIntent()  ──────────────────────────────────────────────────►  │   │
│   │   │                                                                   │   │
│   │   ├─► Step 1: POST /api/parse (Python Backend) → Intent JSON        │   │
│   │   ├─► Step 2: POST /api/sign (Next.js Route) → Signed TX            │   │
│   │   └─► Step 3: POST /api/webhook/discord → Notification              │   │
│   │                                                                       │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                                       │                                      │
└───────────────────────────────────────┼──────────────────────────────────────┘
                                        │
                    ┌───────────────────┴───────────────────┐
                    ▼                                       ▼
┌───────────────────────────────────┐   ┌───────────────────────────────────┐
│       PYTHON BACKEND              │   │       NEXT.JS API ROUTE           │
│       (AI Brain)                  │   │       (Blockchain Hands)          │
│                                   │   │                                   │
│   • Gemini 1.5 Pro AI             │   │   • /api/sign/route.ts            │
│   • Intent Parsing                │   │   • @qubic-lib/qubic-ts-library   │
│   • Fallback Keyword Parser       │   │   • Server-side AGENT_SEED        │
│   • Discord Webhook Proxy         │   │   • Transaction Signing           │
│   • Qubic RPC Proxy               │   │   • Broadcast to Testnet          │
│                                   │   │   • Simulation Fallback           │
│   Endpoints:                      │   │                                   │
│   • GET  /                        │   │   Returns:                        │
│   • GET  /api/status              │   │   • txHash                        │
│   • GET  /api/tick                │   │   • tick                          │
│   • POST /api/parse               │   │   • explorerLink                  │
│   • POST /api/webhook/discord     │   │   • simulated (bool)              │
│                                   │   │                                   │
└───────────────────────────────────┘   └───────────────────────────────────┘
                                                        │
                                                        ▼
                                        ┌───────────────────────────────────┐
                                        │       QUBIC TESTNET RPC           │
                                        │                                   │
                                        │   https://testnet-rpc.qubic.org   │
                                        │   • Tick Information              │
                                        │   • Balance Queries               │
                                        │   • Transaction Broadcast         │
                                        │                                   │
                                        │   Explorer:                       │
                                        │   https://testnet.qubic.li        │
                                        └───────────────────────────────────┘
```

---

## 🛠️ Technology Stack

### Core Framework

| Technology     | Version  | Purpose                         |
| -------------- | -------- | ------------------------------- |
| **Next.js**    | 15.5.7   | React framework with App Router |
| **React**      | 19.0.0   | UI library                      |
| **TypeScript** | 5.x      | Type safety                     |
| **Turbopack**  | Built-in | Fast bundler                    |

### Styling & UI

| Technology        | Purpose                         |
| ----------------- | ------------------------------- |
| **Tailwind CSS**  | v4 - Utility-first CSS          |
| **Shadcn UI**     | Pre-built accessible components |
| **Framer Motion** | Animations and transitions      |
| **Lucide React**  | Icon library                    |

### Blockchain Integration

| Technology                      | Purpose                          |
| ------------------------------- | -------------------------------- |
| **@qubic-lib/qubic-ts-library** | Official Qubic SDK for signing   |
| **QubicHelper**                 | Transaction creation and signing |
| **Testnet RPC**                 | Network communication            |

### HTTP & State

| Technology      | Purpose                                |
| --------------- | -------------------------------------- |
| **Axios**       | HTTP client for API calls              |
| **React Hooks** | State management (useState, useEffect) |

---

## 📁 Project Structure

```
IntentQ-frontend/frontend/
│
├── app/                           # Next.js App Router
│   ├── layout.tsx                 # Root layout with metadata
│   ├── page.tsx                   # Landing page (/)
│   ├── globals.css                # Global styles + Tailwind
│   │
│   ├── terminal/
│   │   └── page.tsx               # Main terminal interface (/terminal)
│   │
│   └── api/
│       └── sign/
│           └── route.ts           # Transaction signing endpoint
│
├── components/
│   └── ui/                        # Shadcn UI components
│       ├── badge.tsx
│       ├── button.tsx
│       ├── card.tsx
│       ├── input.tsx
│       └── scroll-area.tsx
│
├── lib/
│   ├── api.ts                     # API client & orchestration
│   ├── qubic.ts                   # Qubic SDK wrapper
│   └── utils.ts                   # Tailwind utilities
│
├── public/
│   └── favicon.jpg                # Site favicon
│
├── .env.local                     # Environment variables (secrets)
├── .env.local.example             # Template for env vars
├── package.json                   # Dependencies
├── tsconfig.json                  # TypeScript config
├── tailwind.config.ts             # Tailwind config
└── next.config.ts                 # Next.js config
```

---

## 🎨 UI Components

### 1. Landing Page (`app/page.tsx`)

**Purpose**: Marketing page with hero section and feature cards.

**Features**:

- Animated hero section with glowing effects
- Feature cards highlighting capabilities
- "Launch Terminal" and "Read Docs" CTAs
- Responsive grid layout

**Visual Style**:

```
┌────────────────────────────────────────────────────────────┐
│                                                            │
│                    INTENT_Q                                │
│         Speak to the Qubic Blockchain                      │
│                                                            │
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│   │ 🧠 AI        │  │ ⚡ Real TX   │  │ 🚀 Nostromo  │   │
│   │ Parsing      │  │ Signing      │  │ Support      │   │
│   └──────────────┘  └──────────────┘  └──────────────┘   │
│                                                            │
│         [ Launch Terminal ]    [ Read Docs ]               │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

### 2. Terminal Interface (`app/terminal/page.tsx`)

**Purpose**: Main interaction point for blockchain commands.

**Components**:

#### Header Bar

```typescript
// Status indicators
- Online/Offline badge
- Current tick display
- Wallet balance
- AI mode indicator
- Network badge
```

#### Message History

```typescript
// Chat-style message display
- User messages (right-aligned, green border)
- Agent messages (left-aligned, dark background)
- Transaction cards (styled by action type)
```

#### Transaction Cards

```typescript
// Styled based on action type
interface CardStyle {
  border: string;      // Border color/gradient
  glow: string;        // Shadow glow effect
  badge: string;       // Badge styling
  badgeText: string;   // Badge label
  icon: ReactNode;     // Lucide icon
}

// Action-specific styles:
- nostromo_buy  → Gold/Purple gradient, rocket icon
- transfer      → Emerald green, arrow icon
- balance       → Blue, wallet icon
- protocol_launch → Cyan gradient, code icon
```

#### Loading States

```typescript
// Phase-based loading indicator
type LoadingPhase =
  | "idle"
  | "parsing" // 🧠 AI Parsing Intent...
  | "syncing" // 📡 Syncing with Qubic Heartbeat...
  | "signing" // 🔐 Signing Transaction...
  | "broadcasting" // 📤 Broadcasting to Network...
  | "complete"; // ✅ Complete!
```

#### Command Input

```typescript
// Terminal-style input
- Green cursor animation
- Monospace font
- Disabled during processing
- Submit button with loading state
```

### 3. API Client (`lib/api.ts`)

**Purpose**: Orchestrates the complete transaction flow.

**Key Functions**:

```typescript
export const api = {
  // Health check
  getHealth(): Promise<HealthResponse | null>

  // Wallet status
  getStatus(): Promise<StatusResponse | null>

  // Current tick
  getTick(): Promise<{ tick: number; target_tick: number } | null>

  // Main flow: Parse → Sign → Broadcast → Notify
  sendIntent(text: string): Promise<IntentResponse>

  // Discord notification (success or failure)
  notifyDiscord(action: string, txData: SignResponse): Promise<void>
  notifyDiscordFailed(action: string, targetId: string, amount: number, error: string): Promise<void>
}
```

**Flow Diagram**:

```
sendIntent("Buy 5k Nostromo IPO")
    │
    ├─► POST /api/parse
    │   Response: { action: "nostromo_buy", amount: 5000, target_id: "AAA..." }
    │
    ├─► POST /api/sign
    │   Response: { success: true, txHash: "7a3f...", tick: 14554941 }
    │
    └─► POST /api/webhook/discord
        Response: { success: true, message: "Notification sent" }
```

### 4. Qubic SDK Wrapper (`lib/qubic.ts`)

**Purpose**: Wraps the official Qubic TypeScript SDK for signing.

**Key Functions**:

```typescript
// Get current tick from RPC or backend
export async function getCurrentTick(): Promise<number>;

// Create and sign a transaction
export async function createSignedTransaction(
  seed: string,
  targetId: string,
  amount: number,
  tickOffset?: number
): Promise<SignedTransaction>;

// Broadcast to network
export async function broadcastTransaction(
  txData: Uint8Array
): Promise<BroadcastResult>;

// Validation helpers
export function isValidQubicAddress(address: string): boolean; // 60 uppercase A-Z
export function isValidSeed(seed: string): boolean; // 55 lowercase a-z
```

### 5. Signing Route (`app/api/sign/route.ts`)

**Purpose**: Server-side transaction signing (keeps seed secure).

**Request**:

```typescript
interface SignRequest {
  targetId: string; // 60-char Qubic address
  amount: number; // Amount in QUBIC
  action?: string; // Action type (for Nostromo routing)
  protocol_type?: string; // Phase 2: Multi-seed selection
}
```

**Response**:

```typescript
interface SignResponse {
  success: boolean;
  txHash: string | null;
  tick: number;
  sourceId: string;
  targetId: string;
  amount: number;
  explorerLink: string | null;
  error?: string;
  simulated?: boolean; // true if using simulation fallback
}
```

**Flow**:

```
1. Validate amount > 0
2. If action === 'nostromo_buy', use NOSTROMO_ADDRESS
3. Validate targetId (60 uppercase letters)
4. Check AGENT_SEED from environment
5. If no seed → Simulation mode
6. Create signed transaction with SDK
7. Broadcast to testnet RPC
8. If broadcast fails → Simulation fallback
9. Return result with explorer link
```

---

## 🔐 Environment Variables

### Server-Side (Secure)

```env
# Primary signing seed (55 lowercase letters)
AGENT_SEED=your55characterlowercaseseedhere

# Multi-seed support (Phase 2)
AGENT_SEED_DEFI=...
AGENT_SEED_INFRASTRUCTURE=...
AGENT_SEED_PAYMENTS=...

# Nostromo contract address (60 uppercase letters)
NOSTROMO_ADDRESS=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA

# Network configuration
QUBIC_RPC_URL=https://testnet-rpc.qubic.org
TESTNET_EXPLORER_URL=https://testnet.qubic.li/tx
```

### Client-Side (Public)

```env
# Backend URL (NEXT_PUBLIC_ prefix exposes to browser)
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

---

## 💬 Supported Commands

| Command Type        | Examples                                           | Action Code           |
| ------------------- | -------------------------------------------------- | --------------------- |
| **Balance**         | "What is my balance?", "Check balance"             | `balance`             |
| **Transfer**        | "Send 5000 QUBIC to BZBQ...", "Transfer 10k to..." | `transfer`            |
| **Nostromo IPO**    | "Buy Nostromo IPO", "Invest 5k in Nostromo"        | `nostromo_buy`        |
| **Protocol Launch** | "Launch my DeFi protocol on Nostromo"              | `protocol_launch`     |
| **Validation**      | "Validate my DeFi protocol"                        | `protocol_validation` |

---

## 🎯 Transaction Card Styles

### Nostromo IPO (`nostromo_buy`)

```css
/* Gold to Purple gradient with glow */
border: transparent;
background: linear-gradient(to-br, yellow-500/20, purple-500/20);
box-shadow: 0 0 20px rgba(155, 89, 182, 0.3);
badge: gradient gold → purple, white text
icon: 🚀 Rocket
```

### Transfer (`transfer`)

```css
/* Emerald green accent */
border: emerald-500/50;
background: emerald-500/10;
box-shadow: 0 0 15px rgba(16, 185, 129, 0.2);
badge: emerald background, emerald text
icon: ↗️ ArrowUpRight
```

### Balance (`balance`)

```css
/* Blue accent */
border: blue-500/50;
background: blue-500/10;
box-shadow: 0 0 15px rgba(59, 130, 246, 0.2);
badge: blue background, blue text
icon: 👛 Wallet
```

### Protocol Launch (`protocol_launch`)

```css
/* Cyan gradient with glow */
border: transparent;
background: linear-gradient(to-br, cyan-500/20, blue-500/20);
box-shadow: 0 0 20px rgba(6, 182, 212, 0.3);
badge: gradient cyan → blue, white text
icon: 💻 Code
```

---

## 📊 Console Logging

### Client-Side (Browser Console)

```
[IntentQ] ℹ️ === SEND INTENT START === { input: "Buy 5k Nostromo IPO" }
[IntentQ] 📍 Step 1: Parsing intent with AI backend...
[IntentQ] ✅ Intent parsed successfully { action: "nostromo_buy", ... }
[IntentQ] 📍 Step 2: Signing transaction: nostromo_buy
[IntentQ] ✅ Sign response received { success: true, ... }
[IntentQ] 📍 Step 3: Sending Discord notification...
[IntentQ] ✅ === SEND INTENT END (success) ===
```

### Server-Side (Next.js Terminal)

```
[/api/sign] ℹ️ === SIGN REQUEST RECEIVED ===
[/api/sign] ℹ️ Request body { targetId: "AAA...", amount: 5000, action: "nostromo_buy" }
[/api/sign] ℹ️ Seed status { configured: true, valid: true }
[/api/sign] ✅ Transaction signed { tick: 14554941, ... }
[/api/sign] ✅ === REAL TRANSACTION SUCCESS ===
```

---

## 🔄 Error Handling & Fallbacks

### Simulation Mode

When real signing is unavailable, the system falls back to simulation:

**Triggers**:

- `AGENT_SEED` not configured
- `AGENT_SEED` invalid format
- Qubic RPC unavailable
- Broadcast failure

**Behavior**:

- Generates realistic-looking transaction hash
- Uses real tick from backend (if available)
- Returns `simulated: true` in response
- UI shows "⚠ SIMULATED" badge instead of "✓ REAL TX"

### Network Failures

```typescript
// Tick fetch fallback chain
1. Try Qubic RPC /v1/tick-info
2. Try Qubic RPC /v1/status
3. Try Python backend /api/tick
4. Use timestamp as fallback
```

### Discord Notifications

- Always sent (success or failure)
- Non-blocking (errors logged but not thrown)
- Includes transaction status for monitoring

---

## 📱 Responsive Design

### Breakpoints

| Screen  | Width      | Adjustments                                    |
| ------- | ---------- | ---------------------------------------------- |
| Mobile  | < 640px    | Stacked header, smaller text, full-width cards |
| Tablet  | 640-1024px | 2-column features, medium spacing              |
| Desktop | > 1024px   | 3-column features, full layout                 |

### Mobile Optimizations

- Header collapses to stacked layout
- Touch-friendly input area (larger tap targets)
- Scrollable message history
- Condensed status badges
- Hidden AI mode indicator on small screens

---

## 🚀 Build & Deployment

### Development

```bash
npm run dev
# Opens http://localhost:3000
```

### Production Build

```bash
npm run build
# Output:
# ○ /                 → 190 KB (Static)
# ○ /terminal         → 199 KB (Static)
# ƒ /api/sign         → 0 B (Dynamic)
```

### Deployment Targets

- **Vercel** (Recommended) - Zero-config Next.js hosting
- **Railway** - Container-based deployment
- **Docker** - Custom containerization

---

## 📈 Performance Metrics

| Metric                   | Value       |
| ------------------------ | ----------- |
| First Load JS (Landing)  | 190 KB      |
| First Load JS (Terminal) | 199 KB      |
| Shared Chunks            | 126 KB      |
| Build Time               | ~12 seconds |
| Turbopack Compilation    | ~9 seconds  |

---

## 🔮 Future Roadmap

### Phase 2 (Q1 2026)

- [ ] Voice input ("Hey IntentQ, send 5000...")
- [ ] Multi-seed wallet switching
- [ ] Transaction history persistence
- [ ] Mobile PWA

### Phase 3 (Q2 2026)

- [ ] Wallet Connect integration
- [ ] Multi-language support
- [ ] Smart contract generation
- [ ] Mainnet deployment

---

## 👥 Team

**IntentQ Labs** - Qubic Hackathon 2025

---

## 📄 License

Built for the Qubic Hackathon 2025. All rights reserved.

---

_This report documents the IntentQ Frontend as of December 2025._
