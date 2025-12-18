## 🐛 AI Bug Triage Classifier Pro
**Production-ready AI system that automatically categorizes, prioritizes, and assigns bug reports using advanced NLP**

### 🎯 Project Overview
This tool provides enterprise-grade AI/ML capabilities for software engineering workflows. It automatically analyzes bug descriptions and delivers:
- **Category predictions** (UI/UX, Backend, Security, etc.)
- **Priority & Severity assessment** (High/Medium/Low, Critical/Major/Minor)
- **Duplicate detection** (finds similar existing bugs)
- **Sentiment analysis** (detects urgency and user frustration)
- **Team assignment suggestions** (automated routing)
- **Batch processing** (CSV upload and export)
- **Analytics dashboard** (visualizations and metrics)

### ✨ New Features

#### 🔍 Advanced Analysis
- **Duplicate Detection**: Semantic similarity search finds related bugs (powered by sentence transformers)
- **Severity Classification**: Separate from priority - assesses actual impact (Critical/Major/Minor)
- **Sentiment Analysis**: Detects urgent tone, frustration, or anger in bug reports
- **Team Assignment**: Suggests primary team, secondary teams, and escalation paths

#### 📊 Enhanced UI
- **Three Modes**: Single bug classification, batch upload, analytics dashboard
- **Interactive Visualizations**: Charts for category distribution, priority breakdown, confidence scores
- **Batch Upload**: CSV upload interface with downloadable results
- **Classification History**: Tracks all classifications with search and export

#### 🏗️ Production Features
- **Structured Logging**: JSON-formatted logs with configurable levels
- **Error Handling**: Graceful degradation and detailed error tracking
- **Docker Support**: Multi-stage build with health checks and non-root user
- **Configuration Management**: Environment-based settings via config.py

### 🚀 Quick Start
The application is built with Streamlit and can be run locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the web app
streamlit run app.py
```

Then open http://localhost:8501 and:
- Choose **Single Bug** mode to analyze one bug at a time
- Choose **Batch Upload** to process CSV files
- Choose **Analytics Dashboard** to view classification statistics

### 🛠️ Technologies Used
- **Python 3.9+** — Core programming language
- **Streamlit** — Interactive web application framework
- **Hugging Face Transformers** — Pre-trained NLP models (BART-large-MNLI, DistilBERT)
- **Sentence Transformers** — Semantic similarity and embeddings (all-MiniLM-L6-v2)
- **PyTorch** — Machine learning framework
- **Pandas** — Data manipulation and analysis
- **Plotly** — Interactive visualizations and charts
- **NumPy** — Numerical computing

### 📁 Project Structure

```
bug-ai/
├─ app.py                     # Enhanced Streamlit UI with 3 modes
├─ batch_triage.py            # CLI for batch processing with new features
├─ config.py                  # Configuration management
├─ src/
│  ├─ classifier.py           # Zero-shot classification wrapper
│  ├─ categories.py           # Default labels + priority rules
│  ├─ severity.py             # Severity estimation (Critical/Major/Minor)
│  ├─ sentiment.py            # Sentiment & urgency analysis
│  ├─ similarity.py           # Duplicate detection via embeddings
│  ├─ assignment.py           # Team assignment suggestions
│  ├─ logging_config.py       # Structured logging setup
│  └─ utils.py                # Helpers: normalization, formatting
├─ data/
│  ├─ samples.csv             # Sample bug data
│  └─ labels.txt              # Custom label definitions
├─ tests/
│  ├─ test_batch.py           # Batch processing tests
│  ├─ test_priority.py        # Priority heuristics tests
│  ├─ test_json_output.py     # JSON output tests
│  └─ test_new_features.py    # Tests for new features
├─ requirements.txt           # Python dependencies
├─ Dockerfile                 # Production-ready Docker image
├─ .dockerignore              # Docker build exclusions
└─ README.md                  # This file
```

---

### 📦 Installation
Ensure Python 3.9+ is installed. Then create a virtual environment and install dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install streamlit transformers torch pandas
```

Optionally, capture dependencies:

```bash
pip freeze > requirements.txt
```

### ▶️ Quick Start
Run the Streamlit app locally:

```bash
streamlit run app.py
```

Then open the provided local URL (typically http://localhost:8501).

### 🧠 How It Works
This prototype uses zero-shot text classification with the `facebook/bart-large-mnli` model via the Transformers pipeline. Instead of training on labeled bug data, it compares a bug description against candidate labels and returns probability scores for each label.

Core idea:

```python
from transformers import pipeline

classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

bug_text = "App crashes when uploading images larger than 5MB."
labels = [
    "UI/UX",
    "Backend",
    "Performance",
    "Security",
    "Database",
    "API",
    "DevOps",
    "Accessibility",
]

result = classifier(
    bug_text,
    candidate_labels=labels,
    hypothesis_template="This issue is related to {}.",
    multi_label=True,
)

# result["labels"] sorted by confidence in result["scores"]
```

- **Zero-shot classification**: No task-specific training required
- **Multi-label support**: Bugs may span multiple areas (e.g., API + Security)
- **Confidence scores**: Useful for ranking and triage automation

### 🏷️ Default Categories & Priority Rules
Default labels (editable):

- UI/UX
- Backend
- Performance
- Security
- Database
- API
- DevOps
- Accessibility
- Documentation
- Testing

Simple priority heuristics (example):

- High: Mentions of security vulnerabilities (e.g., “XSS”, “SQL injection”), crashes/data-loss, or production outages
- Medium: Regressions, broken workflows, degraded performance affecting many users
- Low: Minor UI issues, typos, non-blocking cosmetic problems

You can implement priority as a set of keyword rules applied to the bug text and/or top labels.

### ⚙️ Configuration & Customization
- Add or remove labels in `src/categories.py`
- Adjust the `hypothesis_template` to fit your taxonomy wording
- Turn `multi_label` on/off depending on your triage needs
- Extend with additional post-processing: mapping labels to owners/teams, auto-priority, suggested assignees

### 📊 Evaluation (Optional)
If you have historical bug data:

- Create a labeled dataset (CSV with `description`, `category`) and evaluate precision/recall vs. human labels
- Use confidence thresholds to balance precision vs. coverage
- Track drift: reassess categories periodically as product evolves

### 🔐 Security & Privacy
- Inference runs locally; model weights are downloaded from Hugging Face on first use
- Avoid sending sensitive bug content to external services
- Consider model card and license terms for `facebook/bart-large-mnli`

### 🚢 Deployment
- Local: `streamlit run app.py`
- Containerize: Add `Dockerfile` and run in your CI/CD pipeline
- Streamlit Community Cloud: Deploy with `requirements.txt` and `app.py`

### 📦 Batch Triage
Process a CSV of bug reports and generate triage output with top-k labels and threshold filtering.

Basic usage (mock mode for speed):

```bash
cd /Users/chin/Desktop/bug-ai
python3 -m pip install pandas
BUG_AI_MOCK=1 python3 batch_triage.py data/samples.csv data/triaged_mock.csv --topk 3 --threshold 0.6
```

Full run with the real model:

```bash
cd /Users/chin/Desktop/bug-ai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python3 batch_triage.py data/samples.csv data/triaged.csv --topk 3 --threshold 0.6
```

Output columns:
- **top_label**: highest-confidence category
- **top_confidence**: confidence score for top label
- **priority**: heuristic suggestion (High/Medium/Low)
- **topk_labels**: top-k labels with scores (e.g., "Performance (0.82), Backend (0.67)")
- **labels_above_threshold**: labels with scores ≥ threshold
- **threshold**: threshold value used per row

Notes:
- Mock mode (`BUG_AI_MOCK=1`) is deterministic and fast; ideal for CI and local validation.
- First real-model run downloads `facebook/bart-large-mnli` and may take a few minutes.

#### Custom Labels & JSON Output
- Custom labels (override defaults):
```bash
python3 batch_triage.py data/samples.csv data/triaged_custom.csv --labels "Security, Backend, API" --topk 2 --threshold 0.5
# or from file
python3 batch_triage.py data/samples.csv data/triaged_custom.csv --labels-file labels.txt
```
- JSONL output (structured for pipelines):
```bash
python3 batch_triage.py data/samples.csv data/triaged.jsonl --format json --topk 3 --threshold 0.6
```
Each JSONL record includes `topk_label_scores` and `label_scores_above_threshold` arrays of `{label, score}` pairs.

#### UI Enhancements (Streamlit)
- Sidebar controls for `Top-K` and `Confidence threshold`
- Tables show top-k labels and labels above threshold

#### Hypothesis Template Override
- Customize the zero-shot framing:
```bash
python3 batch_triage.py data/samples.csv data/triaged.csv --hypothesis-template "This bug is about {}."
```

### 🐳 Docker Deployment
Build and run the application in a container:

```bash
docker build -t bug-ai-classifier .
docker run -p 8501:8501 bug-ai-classifier
```

Then open http://localhost:8501 in your browser.

For batch triage with Docker:
```bash
docker run -v $(pwd)/data:/app/data bug-ai-classifier \
  python batch_triage.py data/samples.csv data/triaged.csv --topk 3 --threshold 0.6
```

### 🔄 CI/CD
A GitHub Actions workflow is included at `.github/workflows/ci.yml` that:
- Runs all unit tests in mock mode
- Generates batch triage outputs (CSV and JSONL)
- Validates file generation

This ensures the pipeline works without downloading large models in CI.

### 🧩 Troubleshooting
- Model download fails: Ensure internet access and sufficient disk space
- `torch` install issues on macOS: Upgrade pip and use Python 3.9+; see PyTorch install notes
- Slow inference: Enable `cache_dir`, use MPS (Apple Silicon) or GPU if available

### 🗺️ Roadmap Ideas
- Fine-tune a classifier on your bug corpus
- Add team routing suggestions and SLA-aware priority
- Support multilingual bug descriptions
- Integrate with issue trackers (Jira, GitHub Issues)

### 📚 References
- Transformers Zero-Shot docs: https://huggingface.co/docs/transformers/tasks/zero_shot_classification
- BART-large-MNLI model card: https://huggingface.co/facebook/bart-large-mnli
- Streamlit docs: https://docs.streamlit.io/

---

### 🙌 Contributing
Pull requests are welcome. For substantial changes, open an issue first to discuss the scope and approach.

