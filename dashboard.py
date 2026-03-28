"""
News Dashboard — Simple Flask Web UI
=====================================
Displays collected news articles from CSV and MongoDB in a browser.
Two tabs: CSV view and MongoDB view.

Usage:
    python dashboard.py
    Open http://localhost:5001 in your browser.
"""

import os
import csv
import glob
from flask import Flask, render_template_string, request

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Shared styles + layout
# ---------------------------------------------------------------------------
BASE_STYLE = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
       background: #0f172a; color: #e2e8f0; padding: 2rem; }
h1 { font-size: 2rem; margin-bottom: 0.5rem; color: #38bdf8; }
.subtitle { color: #94a3b8; margin-bottom: 1.5rem; }
.tabs { display: flex; gap: 0; margin-bottom: 2rem; }
.tab { padding: 0.7rem 1.5rem; background: #1e293b; color: #94a3b8;
       text-decoration: none; font-weight: 600; font-size: 0.95rem;
       border: 1px solid #334155; }
.tab:first-child { border-radius: 8px 0 0 8px; }
.tab:last-child { border-radius: 0 8px 8px 0; }
.tab.active { background: #38bdf8; color: #0f172a; border-color: #38bdf8; }
.stats { display: flex; gap: 1.5rem; margin-bottom: 2rem; flex-wrap: wrap; }
.stat { background: #1e293b; padding: 1rem 1.5rem; border-radius: 12px; min-width: 140px; }
.stat-num { font-size: 1.8rem; font-weight: 700; color: #38bdf8; }
.stat-label { font-size: 0.85rem; color: #94a3b8; }
.topic-group { margin-bottom: 2rem; }
.topic-title { font-size: 1.2rem; font-weight: 600; color: #f1f5f9;
               padding: 0.75rem 1rem; background: #1e293b; border-radius: 8px 8px 0 0;
               border-left: 4px solid #38bdf8; }
.article { background: #1e293b; border-bottom: 1px solid #334155;
           padding: 1rem 1rem 1rem 1.5rem; }
.article:last-child { border-radius: 0 0 8px 8px; border-bottom: none; }
.article h3 { font-size: 1rem; margin-bottom: 0.3rem; }
.article h3 a { color: #e2e8f0; text-decoration: none; }
.article h3 a:hover { color: #38bdf8; text-decoration: underline; }
.meta { font-size: 0.8rem; color: #64748b; }
.summary { font-size: 0.85rem; color: #94a3b8; margin-top: 0.4rem;
           font-style: italic; }
.source-badge { background: #334155; padding: 2px 8px; border-radius: 4px;
                font-size: 0.75rem; color: #38bdf8; }
.file-picker { margin-bottom: 2rem; }
.file-picker select { background: #1e293b; color: #e2e8f0; border: 1px solid #334155;
                      padding: 0.5rem 1rem; border-radius: 8px; font-size: 0.9rem; }
.empty { text-align: center; color: #64748b; padding: 3rem; }
.mongo-status { display: inline-block; padding: 4px 12px; border-radius: 20px;
                font-size: 0.8rem; font-weight: 600; }
.mongo-up { background: #065f46; color: #34d399; }
.mongo-down { background: #7f1d1d; color: #fca5a5; }
table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
th { background: #1e293b; padding: 0.75rem 1rem; text-align: left;
     font-size: 0.85rem; color: #94a3b8; border-bottom: 2px solid #334155; }
td { padding: 0.75rem 1rem; border-bottom: 1px solid #1e293b;
     font-size: 0.9rem; max-width: 350px; overflow: hidden;
     text-overflow: ellipsis; white-space: nowrap; }
td a { color: #38bdf8; text-decoration: none; }
td a:hover { text-decoration: underline; }
tr:hover td { background: #1e293b; }
.filter-bar { display: flex; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap; align-items: center; }
.filter-bar select, .filter-bar input { background: #1e293b; color: #e2e8f0;
    border: 1px solid #334155; padding: 0.5rem 1rem; border-radius: 8px; font-size: 0.9rem; }
.filter-bar input { min-width: 250px; }
"""

# ---------------------------------------------------------------------------
# CSV page template
# ---------------------------------------------------------------------------
CSV_TEMPLATE = (
    "<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>"
    "<meta name='viewport' content='width=device-width, initial-scale=1.0'>"
    "<title>Daily News Curator</title><style>"
    + BASE_STYLE
    + """
</style></head><body>
    <h1>Daily News Curator</h1>
    <p class="subtitle">AI-powered news aggregation with Amazon Nova Act</p>
    <div class="tabs">
        <a class="tab active" href="/">CSV Data</a>
        <a class="tab" href="/mongo">MongoDB Data</a>
    </div>

    {% if csv_files %}
    <div class="file-picker">
        <form method="get">
            <label>CSV file: </label>
            <select name="file" onchange="this.form.submit()">
            {% for f in csv_files %}
                <option value="{{ f }}" {{ 'selected' if f == selected_file }}>{{ f }}</option>
            {% endfor %}
            </select>
        </form>
    </div>
    {% endif %}

    <div class="stats">
        <div class="stat"><div class="stat-num">{{ articles | length }}</div><div class="stat-label">Articles</div></div>
        <div class="stat"><div class="stat-num">{{ topics | length }}</div><div class="stat-label">Topics</div></div>
        <div class="stat"><div class="stat-num">{{ sources }}</div><div class="stat-label">Sources</div></div>
    </div>

    {% if not articles %}
    <div class="empty"><p>No articles yet. Run <code>python news_curator.py</code> first!</p></div>
    {% endif %}

    {% for topic in topics %}
    <div class="topic-group">
        <div class="topic-title">{{ topic }}</div>
        {% for art in articles if art.topic == topic %}
        <div class="article">
            <h3>{% if art.link %}<a href="{{ art.link }}" target="_blank">{{ art.headline }}</a>{% else %}{{ art.headline }}{% endif %}</h3>
            {% if art.summary %}<div class="summary">{{ art.summary }}</div>{% endif %}
            <div class="meta"><span class="source-badge">{{ art.source }}</span>&nbsp; {{ art.fetched_at[:16] }}</div>
        </div>
        {% endfor %}
    </div>
    {% endfor %}
</body></html>
"""
)

# ---------------------------------------------------------------------------
# MongoDB page template
# ---------------------------------------------------------------------------
MONGO_TEMPLATE = (
    "<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>"
    "<meta name='viewport' content='width=device-width, initial-scale=1.0'>"
    "<title>Daily News Curator — MongoDB</title><style>"
    + BASE_STYLE
    + """
</style></head><body>
    <h1>Daily News Curator</h1>
    <p class="subtitle">AI-powered news aggregation with Amazon Nova Act</p>
    <div class="tabs">
        <a class="tab" href="/">CSV Data</a>
        <a class="tab active" href="/mongo">MongoDB Data</a>
    </div>

    <div class="stats">
        <div class="stat"><div class="stat-num">{{ total }}</div><div class="stat-label">Total in DB</div></div>
        <div class="stat"><div class="stat-num">{{ topic_count }}</div><div class="stat-label">Topics</div></div>
        <div class="stat"><div class="stat-num">{{ source_count }}</div><div class="stat-label">Sources</div></div>
        <div class="stat">
            <span class="mongo-status {{ 'mongo-up' if connected else 'mongo-down' }}">
                {{ 'Connected' if connected else 'Disconnected' }}
            </span>
            <div class="stat-label" style="margin-top:0.3rem">MongoDB</div>
        </div>
    </div>

    {% if connected %}
    <div class="filter-bar">
        <form method="get">
            <select name="topic" onchange="this.form.submit()">
                <option value="">All Topics</option>
                {% for t in all_topics %}
                <option value="{{ t }}" {{ 'selected' if t == selected_topic }}>{{ t }}</option>
                {% endfor %}
            </select>
        </form>
    </div>

    {% if articles %}
    <table>
        <thead>
            <tr><th>#</th><th>Topic</th><th>Headline</th><th>Source</th><th>Summary</th><th>Fetched</th></tr>
        </thead>
        <tbody>
        {% for art in articles %}
            <tr>
                <td>{{ loop.index }}</td>
                <td>{{ art.topic[:30] }}</td>
                <td>{% if art.link %}<a href="{{ art.link }}" target="_blank">{{ art.headline }}</a>{% else %}{{ art.headline }}{% endif %}</td>
                <td><span class="source-badge">{{ art.source }}</span></td>
                <td title="{{ art.summary }}">{{ art.summary[:60] }}{% if art.summary|length > 60 %}...{% endif %}</td>
                <td>{{ art.fetched_at[:16] }}</td>
            </tr>
        {% endfor %}
        </tbody>
    </table>
    {% else %}
    <div class="empty"><p>No articles in MongoDB yet.</p></div>
    {% endif %}

    {% else %}
    <div class="empty">
        <p>MongoDB is not running.</p>
        <p style="margin-top:1rem; font-size:0.9rem; color:#64748b;">
            Start it with: <code>mongod --dbpath ./mongodb_data</code>
        </p>
    </div>
    {% endif %}
</body></html>
"""
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def load_csv(filepath: str) -> list[dict]:
    articles = []
    with open(filepath, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            articles.append(row)
    return articles


def get_csv_files() -> list[str]:
    files = glob.glob(os.path.join(DATA_DIR, "news_*.csv"))
    files.sort(key=os.path.getmtime, reverse=True)
    return [os.path.basename(f) for f in files]


def get_mongo_data(topic_filter: str = ""):
    """Fetch articles from MongoDB. Returns (connected, articles, all_topics)."""
    try:
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        client.admin.command("ping")
        db = client["news_curator"]

        all_topics = sorted(db.articles.distinct("topic"))

        query = {"topic": topic_filter} if topic_filter else {}
        articles = list(
            db.articles.find(query, {"_id": 0})
            .sort("fetched_at", -1)
        )
        client.close()
        return True, articles, all_topics
    except Exception:
        return False, [], []


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
class Art:
    def __init__(self, d):
        self.topic = d.get("topic", "")
        self.headline = d.get("headline", "")
        self.link = d.get("link", "")
        self.source = d.get("source", "")
        self.summary = d.get("summary", "")
        self.fetched_at = d.get("fetched_at", "")


@app.route("/")
def index():
    csv_files = get_csv_files()
    selected_file = request.args.get("file", csv_files[0] if csv_files else None)

    articles = []
    if selected_file:
        filepath = os.path.join(DATA_DIR, os.path.basename(selected_file))
        if os.path.exists(filepath):
            articles = load_csv(filepath)

    art_objects = [Art(a) for a in articles]
    topics = list(dict.fromkeys(a.topic for a in art_objects))
    sources = len(set(a.source for a in art_objects))

    return render_template_string(
        CSV_TEMPLATE,
        articles=art_objects,
        topics=topics,
        sources=sources,
        csv_files=csv_files,
        selected_file=selected_file,
    )


@app.route("/mongo")
def mongo_view():
    selected_topic = request.args.get("topic", "")
    connected, articles, all_topics = get_mongo_data(selected_topic)

    art_objects = [Art(a) for a in articles]
    source_count = len(set(a.source for a in art_objects))

    return render_template_string(
        MONGO_TEMPLATE,
        connected=connected,
        articles=art_objects,
        all_topics=all_topics,
        selected_topic=selected_topic,
        total=len(art_objects),
        topic_count=len(all_topics),
        source_count=source_count,
    )


if __name__ == "__main__":
    print("Starting News Dashboard at http://localhost:5001")
    print("  CSV view:   http://localhost:5001/")
    print("  Mongo view: http://localhost:5001/mongo")
    print("Press Ctrl+C to stop.\n")
    app.run(debug=True, port=5001)
