# CopilotKit GenUI Sales Demo

This is a small Next.js app that uses CopilotKit's Built-in Agent with Gemini, plus a Python AI backend using FastAPI, LangGraph, LangChain, and Pandas.

## What It Shows

- a real SQLite relational database with `customers`, `products`, and ID-only `sales` tables
- a Python LangGraph workflow that queries the database, joins the tables, plans the analysis, and returns GenUI-ready dashboard JSON
- a server-side CopilotKit tool that calls the Python AI backend before the LLM answers
- Gemini configured through `BuiltInAgent` in [app/api/copilotkit/route.ts](app/api/copilotkit/route.ts)
- a frontend generated UI tool, `render_sales_dashboard`, registered with `useComponent`

## Setup

Install Node.js first if `node` and `npm` are not available on your PATH.

```bash
npm install
```

Create `.env.local`:

```bash
GOOGLE_API_KEY=your_google_gemini_api_key
PYTHON_AI_API_URL=http://127.0.0.1:8000
PYTHON_AI_USE_LLM=false
DATABASE_URL=sqlite:///./python-api/sales_demo.db
```

Set up the Python AI backend:

```bash
cd python-api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

If the Windows `python` alias is broken, use your Anaconda Python path instead:

```bash
C:\Users\Dayyan\anaconda3\python.exe -m venv .venv
```

Create and seed the relational sample database:

```bash
cd python-api
.venv\Scripts\activate
python -m app.seed_db
```

Run the Python AI backend in terminal 1:

```bash
npm run python:dev
```

Run the Next.js app in terminal 2:

```bash
npm run dev
```

Open `http://localhost:3000` and try prompts like:

- `Show total revenue by region`
- `Which customers bought the most?`
- `Compare product revenue`
- `Show Enterprise segment sales`
