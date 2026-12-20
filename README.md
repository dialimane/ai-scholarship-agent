# 🎓 Autonomous AI Scholarship Application Agent

An AI-powered web automation tool built with **Python**, **Streamlit**, **Browser-Use**, and **Google Gemini API**. It automates the repetitive process of creating accounts, filling out admission forms, and uploading documents on international university portals.

## ✨ Key Features
- **Autonomous Web Navigation:** Uses an AI browser agent to navigate university portals and fill out complex application forms automatically.
- **Human-in-the-Loop (HITL):** Dynamically pauses and prompts the user via a desktop dialog (`tkinter`) whenever an OTP verification code or missing required field is encountered.
- **Interactive Dashboard:** Clean RTL-supported **Streamlit** UI for managing student profiles, guardian info, academic records, and PDF/image documents.
- **Draft-First Safety:** Automatically saves applications as drafts before final submission for human review.

## 🛠️ Tech Stack
- **Language:** Python
- **AI Model:** Google Gemini (`gemini-2.5-flash` via `langchain-google-genai`)
- **Web Automation:** `browser-use` & Playwright
- **Frontend UI:** Streamlit

## 🚀 How to Run Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/dialimane/ai-scholarship-agent.git](https://github.com/dialimane/ai-scholarship-agent.git)
   cd ai-scholarship-agent
