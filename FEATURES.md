# 🚀 New Features Guide

## Overview
The AI Bug Triage Classifier has been significantly enhanced with production-ready features that make it suitable for enterprise deployment.

---

## 🎯 Feature Summary

### 1. **Duplicate Detection** 🔍
Finds similar bugs using semantic embeddings to identify potential duplicates.

**How it works:**
- Uses Sentence Transformers (all-MiniLM-L6-v2) to create embeddings
- Computes cosine similarity between bug descriptions
- Configurable similarity threshold (default: 0.7)

**Benefits:**
- Reduces duplicate bug reports
- Links related issues automatically
- Saves triage time by referencing existing bugs

**Usage in UI:**
- Enable "Duplicate detection" in sidebar
- Adjust similarity threshold as needed
- View similar bugs in the "Duplicates" tab

**Code example:**
```python
from src.similarity import SimilarityDetector

detector = SimilarityDetector()
similar = detector.find_similar(
    query_text="App crashes during upload",
    corpus_texts=historical_bugs,
    corpus_ids=bug_ids,
    top_k=5,
    threshold=0.7
)
```

---

### 2. **Severity Classification** ⚠️
Separate severity assessment (Critical/Major/Minor) independent from priority.

**Severity Levels:**
- **Critical**: Data loss, security breaches, system outages, production down
- **Major**: Crashes, broken features, significant user impact, performance degradation
- **Minor**: Typos, cosmetic issues, minor UI problems, enhancements

**Why separate from priority?**
- Priority = urgency (when to fix)
- Severity = impact (how bad it is)
- Example: Minor UI typo on homepage = High Priority (visible), Low Severity (no impact)

**Benefits:**
- Better resource allocation
- More accurate SLA management
- Improved stakeholder communication

**Code example:**
```python
from src.severity import estimate_severity

severity = estimate_severity(
    text="Database corruption causing data loss",
    top_label="Database",
    top_confidence=0.9,
    priority="High"
)
# Returns: "Critical"
```

---

### 3. **Sentiment & Urgency Analysis** 😤
Detects emotional tone and urgency in bug reports.

**Detects:**
- **Urgency**: Keywords like "urgent", "asap", "immediately", "broken"
- **Frustration**: Words like "terrible", "ridiculous", "unacceptable"
- **Exclamation marks**: Multiple "!" indicate heightened emotion

**Why it matters:**
- Identifies customer satisfaction issues
- Prioritizes bugs affecting frustrated users
- Helps escalate time-sensitive issues

**Benefits:**
- Improved customer satisfaction
- Better prioritization based on user emotion
- Early warning for potential churn

**Usage in UI:**
- Enable "Sentiment analysis" in sidebar
- Warnings appear for urgent/frustrated tones
- Sentiment details shown in "Details" tab

**Code example:**
```python
from src.sentiment import SentimentAnalyzer

analyzer = SentimentAnalyzer()
result = analyzer.analyze("URGENT! System is completely broken!")

print(result["is_urgent"])      # True
print(result["is_frustrated"])  # Possibly True
print(result["sentiment"])      # "NEGATIVE"
```

---

### 4. **Team Assignment Suggestions** 👥
Automated routing and escalation recommendations.

**Features:**
- Primary team assignment based on category
- Secondary team CC suggestions for cross-functional issues
- Escalation paths based on priority/severity
- Customizable team mappings

**Default Mappings:**
```
UI/UX → Frontend Team, Design Team
Backend → Backend Team, Infrastructure Team
Security → Security Team + Escalate to Team Lead
Database → Data Team, Backend Team
Performance → Backend Team, Performance Team
```

**Escalation Rules:**
- High Priority + Critical Severity → Team Lead, Engineering Manager
- Medium Priority + Major Severity → Senior Engineer
- Security issues → Always escalate

**Benefits:**
- Automated bug routing
- Faster initial assignment
- Consistent escalation policies
- Reduced manual triage overhead

**Code example:**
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

### 5. **Batch Upload Interface** 📤
CSV upload and download capabilities in the web UI.

**Features:**
- Upload CSV files with bug descriptions
- Select description and ID columns
- Batch process with progress tracking
- Download results as CSV
- Preserves all original columns

**Benefits:**
- Process hundreds of bugs at once
- Export for further analysis
- Integration with issue trackers
- Historical data migration

**How to use:**
1. Select "Batch Upload" mode in sidebar
2. Upload CSV file
3. Select description column
4. Click "Process Batch"
5. Download results

**Expected CSV format:**
```csv
id,description,title
1,"App crashes when uploading files","Crash on upload"
2,"Slow performance during checkout","Performance issue"
```

---

### 6. **Analytics Dashboard** 📊
Visualizations and metrics for classification results.

**Metrics:**
- Total bugs processed
- Priority distribution (High/Medium/Low)
- Severity breakdown (Critical/Major/Minor)
- Average confidence score

**Visualizations:**
- Category distribution (pie chart)
- Priority breakdown (bar chart)
- Recent classifications table
- Confidence trends

**Features:**
- Classification history tracking
- Search and filter capabilities
- Export full history as CSV
- Real-time updates

**Benefits:**
- Track triage patterns over time
- Identify common bug categories
- Monitor classification quality
- Generate reports for management

**Access:**
- Select "Analytics Dashboard" mode in sidebar
- View metrics and charts
- Download history for analysis

---

### 7. **Production Logging** 📝
Structured logging with configurable levels and formats.

**Features:**
- Configurable log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- JSON formatting for log aggregation
- File and console output
- Module-level granularity
- Exception tracking

**Configuration:**
```python
from src.logging_config import setup_logging

logger = setup_logging(
    log_level="INFO",
    log_file="logs/bug_ai.log",
    format_json=True  # For ELK, Splunk, etc.
)
```

**Environment variables:**
```bash
export LOG_LEVEL=DEBUG
export LOG_FILE=/var/log/bug_ai.log
export LOG_FORMAT_JSON=1
```

**Benefits:**
- Production debugging
- Audit trail for compliance
- Performance monitoring
- Error tracking and alerting

---

### 8. **Error Handling & Resilience** 🛡️
Graceful degradation and detailed error tracking.

**Features:**
- Try-catch blocks around all operations
- Fallback values for failures
- Detailed error logging with context
- Partial results on batch failures
- User-friendly error messages

**Example behavior:**
- Sentiment analysis fails → Continue with classification
- Model download fails → Use mock mode or cached model
- Invalid input → Clear error message, no crash

**Benefits:**
- Higher availability
- Better user experience
- Easier troubleshooting
- Production stability

---

### 9. **Caching & Performance** ⚡
Optimizations for speed and resource usage.

**Features:**
- Model caching in Streamlit (`@st.cache_resource`)
- Embedding caching for similarity searches
- Batch processing optimizations
- Progress indicators for long operations

**Performance improvements:**
- First request: ~5-10s (model loading)
- Subsequent requests: <1s per bug
- Batch mode: ~0.5s per bug (amortized)

**Configuration:**
```bash
export HF_HOME=/path/to/cache  # Model cache location
export CACHE_ENABLED=1          # Enable caching
```

---

### 10. **Docker Production Ready** 🐳
Hardened Docker configuration for deployment.

**Security improvements:**
- Non-root user (appuser)
- Minimal base image (python:3.9-slim)
- .dockerignore for clean builds
- Health checks for orchestration

**Features:**
- Health endpoint monitoring
- Environment variable configuration
- Volume mounts for data/logs
- Configurable upload limits

**Health check:**
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python -c "import requests; ..." || exit 1
```

**Usage:**
```bash
docker build -t bug-ai .
docker run -p 8501:8501 \
  -e LOG_LEVEL=INFO \
  -v $(pwd)/data:/app/data \
  bug-ai
```

---

## 🔧 Configuration Options

### Feature Flags (Environment Variables)
```bash
ENABLE_SENTIMENT=1       # Sentiment analysis
ENABLE_SIMILARITY=1      # Duplicate detection
ENABLE_ASSIGNMENT=1      # Team suggestions
BUG_AI_MOCK=1           # Mock mode (testing)
```

### Model Configuration
```bash
CLASSIFICATION_MODEL=facebook/bart-large-mnli
SENTIMENT_MODEL=distilbert-base-uncased-finetuned-sst-2-english
EMBEDDING_MODEL=all-MiniLM-L6-v2
```

### Thresholds
```bash
CONFIDENCE_THRESHOLD=0.5
SIMILARITY_THRESHOLD=0.7
```

---

## 📈 Performance Benchmarks

### Classification Speed (Single Bug)
- **Mock mode**: <1ms
- **Real model (cold start)**: 5-10s (first request only)
- **Real model (warm)**: 200-500ms per bug

### Batch Processing
- **10 bugs**: ~5-10 seconds
- **100 bugs**: ~30-60 seconds
- **1000 bugs**: ~5-10 minutes

### Memory Usage
- **Base**: ~500MB (Streamlit + Python)
- **With models loaded**: ~2-3GB
- **With embeddings**: +500MB per 1000 bugs cached

---

## 🎓 Best Practices

### For Accurate Classifications
1. Use specific, detailed bug descriptions
2. Include error messages and stack traces
3. Mention affected components/features
4. Include reproduction steps

### For Duplicate Detection
1. Build corpus of historical bugs (100+ recommended)
2. Adjust similarity threshold based on precision needs
3. Review suggested duplicates before closing
4. Use structured bug descriptions for better matching

### For Team Assignment
1. Customize team mappings in `src/assignment.py`
2. Update escalation rules based on org structure
3. Review assignments regularly and adjust
4. Consider time zones for global teams

### For Production Deployment
1. Enable structured logging (JSON format)
2. Set up monitoring and alerting
3. Use health checks in orchestration
4. Configure resource limits
5. Implement rate limiting for API access

---

## 🔮 Future Enhancements

**Planned Features:**
- [ ] Multi-language support (i18n)
- [ ] Fine-tuning on custom bug corpus
- [ ] Integration with Jira, GitHub, GitLab
- [ ] Real-time classification API
- [ ] Confidence calibration and active learning
- [ ] Advanced analytics with time series
- [ ] Email/Slack notifications for high-priority bugs
- [ ] Auto-commenting on duplicates
- [ ] SLA tracking and deadline suggestions

**Experimental Features:**
- [ ] Code snippet analysis from bugs
- [ ] Screenshot/image analysis
- [ ] Root cause prediction
- [ ] Fix time estimation
- [ ] Bug clustering and trend detection

---

## 📚 Resources

- [API Documentation](API.md)
- [Main README](README.md)
- [Model Cards on Hugging Face](https://huggingface.co/facebook/bart-large-mnli)
- [Sentence Transformers Docs](https://www.sbert.net/)

---

## 💡 Tips & Tricks

1. **Start with mock mode** for testing workflows before loading heavy models
2. **Use batch mode** for initial triage of backlog
3. **Enable all features** to get maximum value, disable selectively if needed
4. **Review analytics** weekly to identify patterns
5. **Customize labels** to match your product's architecture
6. **Train teams** on how to write triageable bug descriptions
7. **Iterate on thresholds** based on precision/recall needs
8. **Export data** regularly for backup and analysis

---

For implementation details, see [API.md](API.md).
