# ✈️ AI Travel Planner

An AI-powered travel itinerary generator that creates structured, day-by-day vacation plans based on destination, travel dates, and user interests.

This project was built by experimenting with multiple LLM backends and optimizing for **latency, cost, and output quality**.

---

## 🧠 Project Evolution

### Phase 1 — Ollama (Local LLM)
- Fully local deployment
- No API cost
- High latency (8–10 minutes per request)

### Phase 2 — OpenAI API
- Significant reduction in response time
- High-quality structured output
- Higher token usage cost

### Phase 3 — Gemini API
- Balanced cost-performance tradeoff
- Faster response compared to local models
- More cost-efficient than OpenAI

### Parallel Experiment — CrewAI
- Built an agent-based orchestration version
- Compared structured prompting vs multi-agent workflow
- Explored task delegation for itinerary generation

This project demonstrates practical understanding of:
- LLM latency optimization
- API cost engineering
- Backend switching architecture
- Agent-based orchestration

---

## 🚀 Features

- 📅 Day-by-day itinerary generation  
- 🎯 Attraction recommendations  
- 🍽️ Food & restaurant suggestions  
- 📥 Downloadable Markdown travel plan  
- 🔄 Multiple LLM backend support:
  - Ollama (Local)
  - OpenAI
  - Gemini
- 🧠 CrewAI-based orchestration version  
- 🖥️ Streamlit Web Interface  
- 🔌 REST API (Postman tested)

---

## 🏗️ Project Structure

AI-Travel-Planner/
│
├── ui.py # Streamlit UI
├── app.py # REST API (Postman)
├── main.py # CrewAI-based planner
├── gpt.py # OpenAI implementation
├── gemini.py # Gemini implementation
├── ollama.py # Ollama implementation
├── input.txt # Input structure template
└── requirements.txt

---

## 🖥️ Run Streamlit UI

streamlit run ui.py

##🔌 Run API

python app.py
Test endpoints using Postman.

##⚙️ Tech Stack

Python
Streamlit
CrewAI
OpenAI API
Gemini API
Ollama
REST API

##🎯 Key Learnings

Tradeoffs between local inference and API-based LLMs

Managing token costs and response latency

Designing modular multi-backend LLM architecture

Building both UI (Streamlit) and API layers

Agent-based workflow experimentation using CrewAI
