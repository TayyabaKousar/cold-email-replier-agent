# Cold Email Replier Agent

AI-powered cold email generator and auto-replier built with **Streamlit** and **CrewAI**.

## Features

- **Cold email generation** — CrewAI agents analyze your offering and target company, then write a personalized outreach email
- **Smart replies** — Paste an incoming email; the AI drafts a contextual reply
- **Sidebar dashboard** — Configure your company, target company, and API keys in real time
- **Optional auto-send** — SMTP integration to send emails directly from the app
- **Email history** — Review and reuse past generated emails

## Setup

```bash
# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run main.py
```

## Usage

1. Open the app at `http://localhost:8501`
2. In the **sidebar**, paste your **OpenAI API key** (applied immediately)
3. Fill in **Your Company** details (name, role, product, value prop)
4. Set the **Target Company** (name, contact, industry, research notes)
5. Use **Generate Cold Email** for initial outreach, or **Reply to Email** to respond to incoming messages
6. Optionally configure **SMTP** in the sidebar to send emails automatically

## Project Structure

```
├── main.py              # Streamlit UI
├── agents/
│   └── email_crew.py    # CrewAI agents & tasks
├── utils/
│   └── email_utils.py   # Email parsing & SMTP
└── requirements.txt
```

## Agents

| Agent | Role |
|-------|------|
| Email Strategy Analyst | Analyzes context, defines hook angle and CTA |
| Professional Email Writer | Writes concise, human-sounding emails |

## SMTP Notes

For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833) instead of your regular password. Host: `smtp.gmail.com`, Port: `587`.
