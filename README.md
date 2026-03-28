# Daily News Curator

An AI-powered local-first news automation project built with [Amazon Nova Act](https://github.com/aws/nova-act), Python, Flask, and MongoDB.

## What Is Amazon Nova Act?

Amazon Nova Act is a browser-automation agent SDK that lets developers describe UI workflows in natural language and execute them in a real browser. Instead of manually coding every click, selector, and wait condition, you define intent (search, extract, summarize), and Nova Act performs browser actions with model-guided reasoning.

### Why It Is Useful For Developers

- Faster prototyping for browser workflows without writing fragile selector-heavy code
- Easier automation of real websites that change often
- Built-in traces for debugging each browser step visually
- Natural fit for combining AI + Python logic in one script
- Great for local development before cloud deployment

In this project, Nova Act is used to search Google News, extract top articles, generate short summaries, and hand results to Python for storage and visualization.

## Project Highlights

- Parallel topic searches (multiple browser sessions)
- Structured extraction with Pydantic schema validation
- AI-generated one-line article summaries
- Headline deduplication across topics
- Dual persistence: CSV + MongoDB
- Flask dashboard with CSV and MongoDB views
- Trace replay for debugging every action
- Cron automation for daily scheduled runs

## Architecture

```mermaid
flowchart LR
    A[Topics List] --> B[news_curator.py Orchestrator]
    B --> C[Parallel Nova Act Sessions]
    C --> D[Google News Search + Extraction]
    D --> E[Pydantic Validation]
    E --> F[AI Summary Generation]
    F --> G[Deduplication]
    G --> H1[CSV Export data/news_*.csv]
    G --> H2[MongoDB news_curator.articles]
    H1 --> I[Flask Dashboard CSV Tab]
    H2 --> J[Flask Dashboard Mongo Tab]
    C --> K[Trace Logs logs/**/act_*.html]
    K --> L[view_traces.py]
```

## How It Works (Flow)

1. Load API key from `.env`
2. Start parallel Nova Act browser sessions for all configured topics
3. Search Google News and extract top 3 results per topic in structured format
4. Generate short summaries per article
5. Deduplicate repeated headlines
6. Save results to CSV and MongoDB
7. Review output in dashboard and debug traces

## Built With

- [Amazon Nova Act](https://github.com/aws/nova-act)
- [Playwright](https://playwright.dev/python/)
- [Flask](https://flask.palletsprojects.com/)
- [MongoDB](https://www.mongodb.com/)
- [Pydantic](https://docs.pydantic.dev/)

## Prerequisites

- Python 3.10+
- Google Chrome
- MongoDB (optional, for DB storage view)

## Setup

```bash
# 1) Clone
git clone https://github.com/YOUR_USERNAME/ai-news-curator.git
cd ai-news-curator

# 2) Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate

# 3) Install dependencies
pip install -r requirements.txt

# 4) Install Chrome for Playwright/Nova Act
playwright install chrome

# 5) Create API key at https://nova.amazon.com/act
cp .env.example .env
# Edit .env and set NOVA_ACT_API_KEY=your_api_key_here
```

## Run

```bash
source venv/bin/activate

# (Optional) start MongoDB first
mkdir -p mongodb_data
mongod --dbpath ./mongodb_data

# Run the main pipeline
python news_curator.py

# Open dashboard
python dashboard.py
# CSV view:   http://localhost:5001/
# Mongo view: http://localhost:5001/mongo

# Open latest Nova Act trace
python view_traces.py --latest
```

## Schedule Daily Run (Cron)

```bash
bash setup_cron.sh
crontab -l
```

To remove:

```bash
bash setup_cron.sh remove
```

## Configuration

Update topics in `news_curator.py`:

```python
TOPICS = [
    "F1 Formula 1 racing news",
    "AWS Amazon Web Services updates",
    "Geopolitics war latest news",
    "DevOps Kubernetes IT latest updates",
]
```

## Results

### 1) Curator Pipeline Run (Parallel Topic Search)
![Curator Pipeline Run](result_SS/nova%20news%20curator1.png)

### 2) Curator Output With AI Summaries And Persistence
![Curator Output With Summaries](result_SS/nova%20news%20curator2.png)

### 3) Dashboard - CSV View
![Dashboard CSV View](result_SS/dashboard-csv.png)

### 4) Dashboard - MongoDB View
![Dashboard MongoDB View](result_SS/dashboard-mongo.png)

### 5) Nova Act Trace Replay (Step-by-Step Browser Actions)
![Nova Act Trace Replay](result_SS/trace_image.png)

## Repository Structure

```text
ai-news-curator/
|- news_curator.py
|- dashboard.py
|- view_traces.py
|- setup_cron.sh
|- test_setup.py
|- requirements.txt
|- .env.example
|- .gitignore
|- data/
|- logs/
|- mongodb_data/
`- result_SS/
```

## Pre-Push Checklist

- Confirm `.env` is not tracked by Git
- Keep using `.env.example` for shared configuration
- If a key was ever exposed, rotate it from the Nova Act portal

## License

MIT
