# API Reference

## Core Modules

### Classifier (`src/classifier.py`)

#### `ZeroShotClassifier`
Wrapper around Hugging Face zero-shot classification pipeline.

**Constructor:**
```python
ZeroShotClassifier(model_name: str = "facebook/bart-large-mnli", mock: bool | None = None)
```

**Methods:**
- `classify(text, candidate_labels, hypothesis_template, multi_label)` → Dict
  - Returns: `{"sequence": str, "labels": List[str], "scores": List[float]}`

**Example:**
```python
from src.classifier import ZeroShotClassifier

clf = ZeroShotClassifier()
result = clf.classify(
    "App crashes when uploading files",
    candidate_labels=["UI/UX", "Backend", "Performance"],
    hypothesis_template="This issue is related to {}.",
    multi_label=True
)
print(result["labels"][0])  # Top predicted label
```

---

### Severity (`src/severity.py`)

#### `estimate_severity()`
Estimates bug severity based on text patterns and classification results.

**Function:**
```python
estimate_severity(
    text: str,
    top_label: str = None,
    top_confidence: float = 0.0,
    priority: str = None
) → str  # Returns: "Critical", "Major", or "Minor"
```

**Rules:**
- **Critical**: Data loss, security breaches, production outages, system down
- **Major**: Crashes, broken features, significant impact, performance issues
- **Minor**: Typos, cosmetic issues, enhancements, polish

**Example:**
```python
from src.severity import estimate_severity

severity = estimate_severity(
    "Production database is down causing data loss",
    top_label="Database",
    top_confidence=0.9,
    priority="High"
)
print(severity)  # "Critical"
```

---

### Sentiment (`src/sentiment.py`)

#### `SentimentAnalyzer`
Analyzes sentiment and urgency in bug reports.

**Constructor:**
```python
SentimentAnalyzer(mock: bool | None = None)
```

**Methods:**
- `analyze(text: str)` → Dict

**Returns:**
```python
{
    "sentiment": str,          # "POSITIVE", "NEGATIVE", "NEUTRAL"
    "sentiment_score": float,  # 0-1 confidence
    "is_urgent": bool,
    "is_frustrated": bool,
    "urgency_indicators": int,
    "frustration_indicators": int,
    "exclamation_count": int
}
```

**Example:**
```python
from src.sentiment import SentimentAnalyzer

analyzer = SentimentAnalyzer()
result = analyzer.analyze("URGENT! System is broken and not working!")
print(result["is_urgent"])      # True
print(result["sentiment"])      # "NEGATIVE"
```

---

### Similarity (`src/similarity.py`)

#### `SimilarityDetector`
Detects similar bugs using sentence embeddings.

**Constructor:**
```python
SimilarityDetector(mock: bool | None = None)
```

**Methods:**

1. `compute_similarity(text1: str, text2: str)` → float
   - Returns cosine similarity (0-1)

2. `find_similar(query_text, corpus_texts, corpus_ids, top_k, threshold)` → List[Dict]
   - Returns: `[{"id": Any, "text": str, "similarity": float}, ...]`

3. `batch_similarities(texts: List[str])` → np.ndarray
   - Returns NxN similarity matrix

**Example:**
```python
from src.similarity import SimilarityDetector

detector = SimilarityDetector()

# Find similar bugs
similar = detector.find_similar(
    query_text="App crashes during upload",
    corpus_texts=[
        "Application fails when uploading files",
        "UI button misaligned",
        "Database connection timeout"
    ],
    corpus_ids=[101, 102, 103],
    top_k=2,
    threshold=0.7
)

for bug in similar:
    print(f"Bug #{bug['id']}: {bug['similarity']:.2%} similar")
```

---

### Assignment (`src/assignment.py`)

#### `suggest_assignment()`
Suggests team assignments based on classification results.

**Function:**
```python
suggest_assignment(
    top_labels: List[str],
    top_scores: List[float],
    priority: str = "Medium",
    severity: str = "Major",
    custom_mapping: Optional[Dict[str, List[str]]] = None
) → Dict
```

**Returns:**
```python
{
    "primary_team": str,
    "secondary_teams": List[str],
    "escalate_to": List[str],
    "confidence": float
}
```

**Default Team Mappings:**
```python
{
    "UI/UX": ["Frontend Team", "Design Team"],
    "Backend": ["Backend Team", "Infrastructure Team"],
    "Security": ["Security Team", "Backend Team"],
    "Database": ["Data Team", "Backend Team"],
    # ... etc
}
```

**Example:**
```python
from src.assignment import suggest_assignment, format_assignment

assignment = suggest_assignment(
    top_labels=["Security", "Backend"],
    top_scores=[0.9, 0.7],
    priority="High",
    severity="Critical"
)

print(format_assignment(assignment))
# "Primary: Security Team | CC: Backend Team | Escalate to: Team Lead, Engineering Manager"
```

---

### Categories (`src/categories.py`)

#### Constants
```python
DEFAULT_LABELS = [
    "UI/UX", "Backend", "Performance", "Security",
    "Database", "API", "DevOps", "Accessibility",
    "Documentation", "Testing"
]
```

#### `infer_priority()`
```python
infer_priority(text: str, top_labels: List[str], top_scores: List[float]) → str
```
Returns: "High", "Medium", or "Low"

---

### Logging (`src/logging_config.py`)

#### `setup_logging()`
Configure application-wide logging.

```python
setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    format_json: bool = False
) → logging.Logger
```

**Example:**
```python
from src.logging_config import setup_logging, get_logger

# Setup
logger = setup_logging(
    log_level="DEBUG",
    log_file="logs/app.log",
    format_json=True  # For log aggregation
)

# Use anywhere
logger = get_logger("bug_ai")
logger.info("Processing bug #123")
logger.error("Classification failed", exc_info=True)
```

---

## Configuration (`config.py`)

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BUG_AI_MOCK` | `0` | Enable mock mode (1=on) |
| `CLASSIFICATION_MODEL` | `facebook/bart-large-mnli` | Zero-shot model |
| `SENTIMENT_MODEL` | `distilbert-base-uncased-finetuned-sst-2-english` | Sentiment model |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Similarity embeddings |
| `CONFIDENCE_THRESHOLD` | `0.5` | Default confidence threshold |
| `SIMILARITY_THRESHOLD` | `0.7` | Default similarity threshold |
| `LOG_LEVEL` | `INFO` | Logging level |
| `LOG_FILE` | `logs/bug_ai.log` | Log file path |
| `ENABLE_SENTIMENT` | `1` | Enable sentiment analysis |
| `ENABLE_SIMILARITY` | `1` | Enable duplicate detection |
| `ENABLE_ASSIGNMENT` | `1` | Enable team suggestions |

---

## Batch Processing (`batch_triage.py`)

### CLI Usage

```bash
python batch_triage.py INPUT_CSV OUTPUT_CSV [OPTIONS]
```

**Options:**
- `--mock` - Use mock classifier (fast, for testing)
- `--topk N` - Number of top labels to include (default: 3)
- `--threshold F` - Confidence threshold (default: 0.5)
- `--format {csv,json}` - Output format (default: csv)
- `--labels "Label1,Label2,..."` - Custom labels (comma-separated)
- `--labels-file FILE` - Custom labels from file (one per line)
- `--hypothesis-template "..."` - Custom hypothesis template

**Examples:**

```bash
# Basic usage with defaults
python batch_triage.py data/samples.csv data/output.csv

# Mock mode (fast)
BUG_AI_MOCK=1 python batch_triage.py data/samples.csv data/output.csv

# Custom settings
python batch_triage.py data/bugs.csv data/results.csv \
  --topk 5 --threshold 0.6 --format json

# Custom labels
python batch_triage.py data/bugs.csv data/results.csv \
  --labels "Security,Backend,Frontend,Database"
```

### Python API

```python
from batch_triage import triage_dataframe, triage_file
import pandas as pd

# Process DataFrame
df = pd.read_csv("bugs.csv")
results = triage_dataframe(
    df,
    topk=3,
    threshold=0.5,
    labels=["UI/UX", "Backend", "Security"],
    enable_advanced=True  # Enable sentiment, severity, assignment
)

# Or process file directly
triage_file(
    input_path="bugs.csv",
    output_path="results.csv",
    topk=3,
    threshold=0.5,
    fmt="csv"
)
```

### Output Columns

| Column | Type | Description |
|--------|------|-------------|
| `id` | Any | Bug identifier |
| `title` | str | Bug title |
| `description` | str | Bug description |
| `top_label` | str | Highest confidence category |
| `top_confidence` | float | Confidence score (0-1) |
| `priority` | str | High/Medium/Low |
| `severity` | str | Critical/Major/Minor |
| `assigned_team` | str | Suggested primary team |
| `escalate_to` | str | Escalation suggestions |
| `sentiment` | str | POSITIVE/NEGATIVE/NEUTRAL |
| `is_urgent` | bool | Urgency detected |
| `is_frustrated` | bool | Frustration detected |
| `topk_labels` | str | Top-K labels with scores |
| `labels_above_threshold` | str | Labels above threshold |

---

## Testing

Run all tests:
```bash
# Unit tests (mock mode)
python -m pytest tests/

# Or with unittest
python -m unittest discover tests/

# Specific test file
python -m pytest tests/test_new_features.py -v
```

---

## Docker

### Build & Run

```bash
# Build image
docker build -t bug-ai-classifier .

# Run web app
docker run -p 8501:8501 bug-ai-classifier

# Run batch processing
docker run -v $(pwd)/data:/app/data bug-ai-classifier \
  python batch_triage.py data/samples.csv data/output.csv
```

### Environment Variables in Docker

```bash
docker run -p 8501:8501 \
  -e LOG_LEVEL=DEBUG \
  -e ENABLE_SENTIMENT=1 \
  -e CONFIDENCE_THRESHOLD=0.6 \
  bug-ai-classifier
```

---

## Performance Optimization

### Caching Models
Models are cached automatically in `~/.cache/huggingface/`. Set `HF_HOME` to customize:

```bash
export HF_HOME=/path/to/cache
python app.py
```

### Batch Processing Tips
- Use `--mock` flag for testing pipelines
- Process in chunks for large datasets
- Enable logging to track progress: `LOG_LEVEL=INFO`

### GPU Acceleration
To use GPU (if available):
```python
from src.classifier import ZeroShotClassifier

# Modify device in classifier.py
clf = ZeroShotClassifier()
# Change device=-1 to device=0 for GPU
```

---

## Integration Examples

### GitHub Actions
```yaml
- name: Triage Bugs
  run: |
    pip install -r requirements.txt
    BUG_AI_MOCK=1 python batch_triage.py bugs.csv triaged.csv
```

### Python Script Integration
```python
from src.classifier import ZeroShotClassifier
from src.severity import estimate_severity
from src.sentiment import SentimentAnalyzer

def analyze_bug(description: str):
    clf = ZeroShotClassifier()
    result = clf.classify(description, ["UI/UX", "Backend"])
    
    severity = estimate_severity(description)
    
    analyzer = SentimentAnalyzer()
    sentiment = analyzer.analyze(description)
    
    return {
        "category": result["labels"][0],
        "confidence": result["scores"][0],
        "severity": severity,
        "is_urgent": sentiment["is_urgent"]
    }
```

---

For more information, see the [main README](README.md).
