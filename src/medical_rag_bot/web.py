from pathlib import Path
from typing import Optional
from flask import Flask, request, render_template_string

from medical_rag_bot.core import MedicalRAG

app = Flask(__name__)

# Resolve repo root when running via app.py or run.py from the project root.
ROOT_DIR = Path(__file__).resolve().parents[2]
FILES_DIR = ROOT_DIR / "files"
DB_DIR = ROOT_DIR / "chroma_db"

FILES_DIR.mkdir(exist_ok=True)
DB_DIR.mkdir(exist_ok=True)

rag = MedicalRAG(persist_dir=str(DB_DIR))


def reload_knowledge() -> tuple[int, int, Optional[str]]:
    docs = rag.load_documents(str(FILES_DIR)) if FILES_DIR.exists() else {}
    if docs:
        try:
            indexed = rag.index_documents(docs)
            return len(docs), indexed, None
        except Exception as exc:
            return len(docs), 0, str(exc)
    return 0, 0, None


if FILES_DIR.exists() and any(FILES_DIR.glob("*.md")):
    _, _, _ = reload_knowledge()


TEMPLATE = """
<!doctype html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Medical RAG Bot</title>
    <style>
        body {
            margin: 0;
            min-height: 100vh;
            font-family: Inter, system-ui, sans-serif;
            background: radial-gradient(circle at top, #232741 0%, #090d1f 58%, #060712 100%);
            color: #e5e7eb;
        }
        .page {
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 1.5rem;
        }
        .container {
            width: min(1100px, 100%);
            display: grid;
            gap: 1.75rem;
        }
        .hero {
            background: rgba(15, 23, 42, 0.94);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 32px;
            box-shadow: 0 40px 120px rgba(15, 23, 42, 0.28);
            padding: 2.5rem;
            display: grid;
            gap: 1.5rem;
        }
        .hero-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 1rem;
        }
        .hero-title {
            margin: 0;
            font-size: clamp(2rem, 3vw, 3rem);
            line-height: 1.05;
            letter-spacing: -0.03em;
        }
        .hero-subtitle {
            margin: 0.5rem 0 0;
            max-width: 46rem;
            color: #cbd5e1;
            line-height: 1.75;
            font-size: 1rem;
        }
        .hero-card {
            background: rgba(15, 23, 42, 0.92);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 28px;
            padding: 1.75rem;
            display: grid;
            gap: 1rem;
        }
        .hero-card textarea {
            width: 100%;
            min-height: 150px;
            padding: 1.35rem;
            border-radius: 22px;
            border: 1px solid rgba(148, 163, 184, 0.18);
            background: rgba(10, 14, 28, 0.94);
            color: #f8fafc;
            font-size: 1rem;
            resize: vertical;
        }
        .hero-card textarea::placeholder {
            color: #94a3b8;
        }
        .hero-actions {
            display: flex;
            flex-wrap: wrap;
            gap: 0.85rem;
            align-items: center;
        }
        .button-primary,
        .button-secondary {
            border: none;
            border-radius: 999px;
            padding: 0.95rem 1.5rem;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
        }
        .button-primary {
            background: linear-gradient(135deg, #8b5cf6 0%, #4f46e5 100%);
            color: #ffffff;
            box-shadow: 0 18px 50px rgba(79, 70, 229, 0.25);
        }
        .button-primary:hover {
            transform: translateY(-1px);
        }
        .button-secondary {
            background: rgba(255, 255, 255, 0.08);
            color: #e2e8f0;
            border: 1px solid rgba(148, 163, 184, 0.18);
        }
        .button-secondary:hover {
            background: rgba(255, 255, 255, 0.12);
        }
        .status-grid {
            display: grid;
            gap: 1.25rem;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        }
        .status-card {
            background: rgba(15, 23, 42, 0.86);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 28px;
            padding: 1.5rem;
        }
        .status-card h3 {
            margin: 0 0 0.85rem;
            font-size: 1rem;
            color: #f8fafc;
        }
        .status-card p,
        .status-card code {
            margin: 0;
            color: #cbd5e1;
            font-size: 0.95rem;
            line-height: 1.7;
        }
        .status-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.65rem;
            margin-top: 1rem;
        }
        .chip {
            display: inline-flex;
            align-items: center;
            padding: 0.55rem 0.9rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.06);
            color: #cbd5e1;
            font-size: 0.92rem;
        }
        .result-card {
            background: rgba(15, 23, 42, 0.96);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 28px;
            padding: 1.8rem;
            display: grid;
            gap: 1rem;
        }
        .result-card h3 {
            margin: 0;
            color: #ffffff;
            font-size: 1.1rem;
        }
        .result-text {
            white-space: pre-wrap;
            color: #e2e8f0;
            line-height: 1.8;
            font-size: 1rem;
        }
        .source-item {
            background: rgba(255,255,255,0.03);
            border: 1px solid rgba(148, 163, 184, 0.12);
            border-radius: 22px;
            padding: 1rem;
        }
        .source-item h4 {
            margin: 0 0 0.45rem;
            font-size: 0.97rem;
            color: #f8fafc;
        }
        .source-item p {
            margin: 0;
            color: #cbd5e1;
            font-size: 0.95rem;
            line-height: 1.65;
        }
        .footer {
            text-align: center;
            color: #94a3b8;
            font-size: 0.92rem;
            padding-top: 0.5rem;
        }
        a { color: inherit; text-decoration: none; }
    </style>
</head>
<body>
    <div class="page">
        <div class="container">
            <section class="hero">
                <div class="hero-header">
                    <div>
                        <h1 class="hero-title">Medical RAG Bot</h1>
                        <p class="hero-subtitle">Ask clinical questions using your markdown knowledge base. Responses are grounded only in the documents stored in the <code>files</code> folder.</p>
                    </div>
                    <div>
                        <span class="chip">Medical</span>
                    </div>
                </div>
                <div class="hero-card">
                    <form method="post">
                        <textarea id="question" name="question" placeholder="Ask anything about the medical documents..."></textarea>
                        <div class="hero-actions">
                            <button type="submit" class="button-primary">Ask Question</button>
                            <button type="submit" name="reload" value="yes" class="button-secondary">Reload Knowledge</button>
                        </div>
                    </form>
                </div>
            </section>
            <div class="status-grid">
                <div class="status-card">
                    <h3>Knowledge status</h3>
                    <p>Files folder:<br><code>{{ files_path }}</code></p>
                    <p>Documents loaded: <strong>{{ doc_count }}</strong></p>
                    <p>Indexed chunks: <strong>{{ chunk_count }}</strong></p>
                    <p>Last refresh: <strong>{{ last_refresh }}</strong></p>
                </div>
                <div class="status-card">
                    <h3>Indexed documents</h3>
                    <div class="status-list">
                        {% for doc in documents %}
                        <span class="chip">{{ doc }}</span>
                        {% endfor %}
                    </div>
                </div>
            </div>
            {% if result %}
            <div class="result-card">
                <h3>Answer</h3>
                <div class="result-text">{{ result['answer'] }}</div>
                {% if result['chunks'] %}
                <div style="margin-top: 1rem;">
                    <h4 style="color: #f8fafc; margin-bottom: 0.75rem;">Retrieved sources</h4>
                    {% for chunk in result['chunks'] %}
                    <div class="source-item">
                        <h4>{{ chunk['source'] }} — distance {{ '%.3f' % chunk['distance'] }}</h4>
                        <p>{{ chunk['text'][:260] }}{{ '...' if chunk['text']|length > 260 else '' }}</p>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
            </div>
            {% endif %}
            <div class="footer">Powered by Gemini + ChromaDB • Medical RAG Bot</div>
        </div>
    </div>
</body>
</html>
"""

last_refresh = "never"


@app.route("/", methods=["GET", "POST"])
def index():
    global last_refresh
    result = None
    documents = sorted([p.name for p in FILES_DIR.glob("*.md")])

    if request.method == "POST":
        if request.form.get("reload") == "yes":
            docs_loaded, chunks_indexed, error = reload_knowledge()
            last_refresh = "now"
            if error:
                result = {"answer": f"Failed to reload knowledge: {error}", "chunks": []}
            else:
                result = {"answer": f"Reloaded {docs_loaded} documents and indexed {chunks_indexed} chunks.", "chunks": []}
        else:
            question = request.form.get("question", "").strip()
            if question:
                if rag.count() == 0:
                    docs_loaded, chunks_indexed, error = reload_knowledge()
                    if chunks_indexed > 0:
                        last_refresh = "now"
                    if error:
                        result = {"answer": f"Failed to load knowledge: {error}", "chunks": []}
                if rag.count() == 0 and result is None:
                    result = {"answer": "No markdown documents are available in the files folder. Add .md files to the project files directory.", "chunks": []}
                elif result is None:
                    result = rag.answer(question)

    return render_template_string(
        TEMPLATE,
        result=result,
        documents=documents,
        files_path=str(FILES_DIR),
        doc_count=len(rag._documents),
        chunk_count=rag.count(),
        last_refresh=last_refresh,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
