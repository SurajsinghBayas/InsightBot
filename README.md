# 🤖 InsightBot: Slack AI Data MVP

InsightBot is a minimal, production-ready Slack application built to seamlessly turn natural language questions into executable PostgreSQL queries using LangChain. It replies directly in Slack with formatted results, interactive data visualizations, and dynamic CSV exports.

## 🚀 Features

- **Natural Language to SQL**: Powered by LangChain and OpenAI `gpt-4o-mini`.
- **Zero-Dependency Charting**: Automatically detects chartable data sets and renders them inline in Slack using QuickChart.io URLs.
- **CSV Download Support**: Seamlessly streams large SQL result datasets directly into `.csv` files natively from FastAPI endpoints.
- **Sub-Millisecond Caching**: `cachetools` integration intercepts identical queries within a 10-minute window, returning instantaneous results and saving API costs.
- **Enterprise-Grade Security**: Fully implements robust Slack HMAC (`X-Slack-Signature`) dependency interception ensuring zero spoofing.

---

## 🛠️ Technology Stack

- **Backend Routing**: FastAPI (Python 3.11)
- **AI Framework**: LangChain + OpenAI
- **Database Engine**: PostgreSQL + SQLAlchemy
- **Containerization**: Docker & Docker Compose
- **Testing**: PyTest (`pytest-asyncio`, `pytest-mock`, `httpx`)

---

## 💻 Local Development Setup

### Option 1: Docker Compose (Recommended)

1. **Clone the repository**:
   ```bash
   git clone <your-repo-link>
   cd InsightBot
   ```

2. **Setup your environment variables**:
   ```bash
   cp .env.example .env
   # Ensure you populate SLACK_BOT_TOKEN, SLACK_SIGNING_SECRET, and OPENAI_API_KEY
   ```

3. **Spin up the stack**:
   This spins up the FastAPI backend on `http://localhost:8000` alongside a full Postgres 15 database.
   ```bash
   docker-compose up --build
   ```

4. **Seed the dummy data**:
   ```bash
   docker-compose exec web python scripts/init_db.py
   ```

### Option 2: Local Python Environment

1. **Create Virtual Environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

---

## 🧪 Testing

The repository includes a comprehensive `pytest` test suite covering signature verification and endpoint outputs, automatically mocking LLM credit burns.

```bash
PYTHONPATH=. pytest tests/
```

---

## 🌐 Alternative: n8n Flow Deployment

If you prefer to deploy this bot using low-code orchestration instead of running the FastAPI server:
1. Copy the `n8n_workflow.json` from the root directory.
2. In your n8n workspace, click **Import from File** and select it.
3. Configure your API secrets for the HTTP, PostgreSQL, and Slack nodes securely within the n8n UI canvas.

---

## ☁️ Deployment Instructions

To run InsightBot in a live production environment, we highly recommend **Render.com** or **Railway.app** due to their native Docker deployment pipelines and managed Postgres databases.

### Deploying to Render.com

1. Create a [Render.com](https://render.com) account and connect your GitHub.
2. **Create a Database**:
   - Click "New PostgreSQL" and create a managed DB.
   - Once instantiated, copy the **Internal Database URL**.
3. **Create the Web Service**:
   - Click "New Web Service" and select your `InsightBot` GitHub repository.
   - Render automatically detects the `Dockerfile` natively.
4. **Environment Variables**:
   Under the Env Vars section, add exactly what you have in your `.env` file:
   - `SLACK_BOT_TOKEN`: `xoxb-...`
   - `SLACK_SIGNING_SECRET`: `...`
   - `OPENAI_API_KEY`: `sk-...`
   - `DATABASE_URL`: *(paste the Internal Database URL provided by Render)*
   - `APP_BASE_URL`: `https://your-custom-render-app-url.onrender.com`
5. Click **Deploy**.

*After deployment finishes, ensure you plug your new Web Service URL (`https://.../slack/ask-data`) into your Slack API App configuration page specifically under **Slash Commands**!*
