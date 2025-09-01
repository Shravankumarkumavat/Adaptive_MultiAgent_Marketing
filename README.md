# Adaptive Multi-Agent Marketing System

🚀 **Autonomous Marketing with AI Agents**

This project implements a **3-agent AI-driven marketing system** with adaptive memory.  
It was built as part of the **Purple Merit AIML Engineer Technical Assessment (August 2025)**.  
The system demonstrates expertise in **multi-agent collaboration, adaptive learning memory, campaign optimization, and production-ready engineering**.

---

## 🧩 System Overview

PurpleMerit’s client requires an **autonomous marketing system** with specialized agents that collaborate to optimize lead management, campaign execution, and customer engagement.

### Agents Implemented

1. **Lead Triage Agent**
   - Categorizes incoming leads (e.g., Campaign Qualified, Cold Lead, Inquiry).
   - Assigns priority scores and hands off to Engagement Agent.

2. **Engagement Agent**
   - Plans personalized outreach (Email, SMS, Social, Ads).
   - Uses **episodic memory** (successful playbooks) + **semantic knowledge graph** (topics/channels).
   - Executes outreach and records actions.

3. **Campaign Optimization Agent**
   - Monitors campaign KPIs (CTR, ROAS, conversions).
   - Recommends optimizations or escalates to managers.
   - Records optimization episodes in memory.

---

## 🧠 Adaptive Memory Architecture

Agents adapt over time using a **hybrid memory design**:

- **Short-Term Memory** → Context of current handoff or conversation.
- **Long-Term Memory** → Customer preferences and past interactions.
- **Episodic Memory** → Successful action sequences with outcome scores.
- **Semantic Memory** → Knowledge graph of marketing concepts, channels, and relationships.

Includes **memory consolidation + retrieval algorithms** for adaptive learning.

---

## ⚡ Technical Features

- **MCP Server/Client** for secure marketing data access.
- **JSON-RPC 2.0** for inter-agent communication.
- **Transport via WebSocket + HTTP** for real-time campaign updates.
- **Agent Handoff Protocols** preserving context.
- **Production-ready deployment runbooks** (Docker, config, scaling).
- **Logging & Monitoring** for actions, errors, and KPIs.

---

(Note:- Store the dataset in data/raw/ folder )
## 🛠️ Installation & Setup

```bash
# Clone repository
git clone https://github.com/Shravankumarkumavat/Adaptive_MultiAgent_Marketing.git
cd Adaptive_MultiAgent_Marketing

# Create virtual environment
python -m venv venv
source venv/bin/activate   # (Linux/Mac)
venv\Scripts\activate      # (Windows)

# Install dependencies
pip install -r requirements.txt

# run the code
python src/main.py

