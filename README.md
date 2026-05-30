# 🤖 AI Code Reviewer

> Automated code review microservice that uses Google Gemini AI 
> to review GitHub Pull Requests and post intelligent feedback.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![Gemini](https://img.shields.io/badge/Gemini-AI-orange)

---

## ✨ How It Works

```
Developer opens PR on GitHub
         ↓
GitHub sends webhook to this app
         ↓
App fetches the code diff
         ↓
Gemini AI reviews the code
         ↓
AI comments posted on PR automatically ✅
```

---

## 🔍 Example AI Review

```
🤖 AI Code Review Complete
🔴 Score: 38/100

🔴 CRITICAL — app.py line 6
   Hardcoded credentials detected
   💡 Use environment variables instead

🔴 CRITICAL — app.py line 10
   SQL injection vulnerability
   💡 Use parameterized queries

🔴 CRITICAL — app.py line 14
   Dangerous eval() usage
   💡 Use ast.literal_eval() instead
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| API | FastAPI + Python 3.11 |
| AI | Google Gemini 3.5 Flash |
| Database | PostgreSQL + SQLAlchemy |
| Cache | Redis |
| Container | Docker Compose |
| Dashboard | Streamlit + Plotly |
| Security | HMAC-SHA256 |

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/harshmemane/ai-code-reviewer
cd ai-code-reviewer
```

### 2. Set up environment
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Start everything with one command
```bash
docker compose up
```

### 4. Open dashboard
```
http://localhost:8501
```

---

## ⚙️ Required Environment Variables

```env
DATABASE_URL=postgresql+asyncpg://reviewer:reviewer123@postgres:5432/code_reviewer
REDIS_URL=redis://redis:6379
SECRET_KEY=your_secret_key
GITHUB_WEBHOOK_SECRET=your_webhook_secret
GEMINI_API_KEY=your_gemini_api_key
GITHUB_TOKEN=your_github_token
```

---

## 📊 Dashboard Features

- 📋 Total PRs reviewed counter
- 🐛 Issues by severity pie chart
- ⭐ Score trends over time
- 📝 Recent reviews list
- 💬 Feedback system

---

## 🏗️ Project Structure

```
ai-code-reviewer/
├── app/
│   ├── main.py               # API + metrics endpoints
│   ├── database.py           # PostgreSQL connection
│   ├── dashboard.py          # Streamlit dashboard
│   ├── models/               # Database models
│   ├── routers/
│   │   └── webhook.py        # GitHub webhook handler
│   └── services/
│       ├── diff_parser.py    # Code diff parsing
│       ├── llm_client.py     # Gemini AI client
│       ├── review_service.py # Review pipeline
│       └── github_service.py # GitHub comments
├── tests/                    # Test files
├── docker-compose.yml        # Full stack config
├── Dockerfile                # App container
├── requirements.txt          # Dependencies
└── .env.example              # Environment template
```

---

## 📈 Performance

- ⚡ Reviews complete in under 30 seconds
- 🔒 HMAC-SHA256 webhook security
- 🗄️ All reviews stored in PostgreSQL
- 📊 Real-time metrics dashboard

---

## 👨‍💻 Author

**Harsh Memane**
- GitHub: [@harshmemane](https://github.com/harshmemane)

---

*Built with ❤️ using FastAPI + Google Gemini AI*