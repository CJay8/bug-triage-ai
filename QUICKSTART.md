# 🚀 Quick Start Guide

Get up and running with the AI Bug Triage Classifier in 5 minutes!

## Installation

### Option 1: Local Setup (Recommended for Development)

```bash
# Clone or navigate to project
cd /path/to/bug-ai

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Run the web app
streamlit run app.py
```

Open http://localhost:8501 in your browser.

### Option 2: Docker (Recommended for Production)

```bash
# Build image
docker build -t bug-ai-classifier .

# Run container
docker run -p 8501:8501 bug-ai-classifier
```

Open http://localhost:8501 in your browser.

### Option 3: Quick Test (Mock Mode)

```bash
# Test without downloading models
BUG_AI_MOCK=1 streamlit run app.py
```

---

## First Steps

### 1. Single Bug Classification

1. **Navigate to app**: Open http://localhost:8501
2. **Enter bug description**:
   ```
   App crashes when uploading images larger than 5MB.
   Users report seeing error 500 on production.
   ```
3. **Select categories** (or use defaults)
4. **Click "Classify Bug"**

**You'll see:**
- ✅ Category predictions with confidence scores
- ✅ Priority (High/Medium/Low)
- ✅ Severity (Critical/Major/Minor)
- ✅ Team assignment suggestions
- ✅ Duplicate detection (if history exists)
- ✅ Sentiment analysis

### 2. Batch Processing

#### Via Web UI:
1. Switch to **"Batch Upload"** mode in sidebar
2. Upload CSV file with bug descriptions
3. Select description column
4. Click "Process Batch"
5. Download results

#### Via Command Line:
```bash
# Create sample CSV
cat > bugs.csv << EOF
id,description
1,"App crashes when uploading files"
2,"Slow performance during checkout"
3,"SQL injection vulnerability in login"
EOF

# Process (mock mode for speed)
BUG_AI_MOCK=1 python3 batch_triage.py bugs.csv results.csv

# View results
cat results.csv
```

### 3. View Analytics

1. Switch to **"Analytics Dashboard"** mode
2. View category distribution, priority breakdown
3. Export history for analysis

---

## Common Use Cases

### Use Case 1: Triage New Bug Report

```bash
# Web UI method:
1. Open app
2. Paste bug description
3. Get instant classification and recommendations

# Command line method:
echo "description" > bug.csv
echo "User cannot login after password reset" >> bug.csv
BUG_AI_MOCK=1 python3 batch_triage.py bug.csv result.csv
cat result.csv
```

### Use Case 2: Process Bug Backlog

```bash
# Export bugs from issue tracker to CSV
# Then run batch processing:
python3 batch_triage.py backlog.csv triaged_backlog.csv \
  --topk 5 \
  --threshold 0.6 \
  --format csv

# Import results back to issue tracker
```

### Use Case 3: Find Duplicate Bugs

```bash
# Build history first by processing some bugs via UI
# Then new bugs will automatically check for duplicates
# Similar bugs shown with similarity percentage
```

### Use Case 4: Custom Categories

```bash
# Create custom labels file
cat > my_labels.txt << EOF
Authentication
Payment
Notifications
Mobile App
Web App
EOF

# Use custom labels
python3 batch_triage.py bugs.csv results.csv \
  --labels-file my_labels.txt
```

---

## Configuration

### Quick Configuration

Create a `.env` file (optional):
```bash
# .env
LOG_LEVEL=INFO
CONFIDENCE_THRESHOLD=0.6
SIMILARITY_THRESHOLD=0.7
ENABLE_SENTIMENT=1
ENABLE_SIMILARITY=1
ENABLE_ASSIGNMENT=1
```

Then load it:
```bash
export $(cat .env | xargs)
streamlit run app.py
```

### Disable Features

```bash
# Disable sentiment analysis
ENABLE_SENTIMENT=0 streamlit run app.py

# Disable duplicate detection  
ENABLE_SIMILARITY=0 streamlit run app.py

# Mock mode (fast, no real ML)
BUG_AI_MOCK=1 streamlit run app.py
```

---

## Testing

### Run All Tests

```bash
# Mock mode (fast, no models)
BUG_AI_MOCK=1 python3 -m unittest discover tests/

# Verbose output
BUG_AI_MOCK=1 python3 -m unittest discover tests/ -v
```

### Test Single Feature

```bash
# Test new features
BUG_AI_MOCK=1 python3 -m unittest tests.test_new_features

# Test batch processing
BUG_AI_MOCK=1 python3 -m unittest tests.test_batch
```

---

## Troubleshooting

### Issue: Model Download Fails
```bash
# Solution: Check internet connection and disk space
# Models are cached in ~/.cache/huggingface/

# Check cache location
ls -lh ~/.cache/huggingface/hub/

# Clear cache if needed
rm -rf ~/.cache/huggingface/
```

### Issue: Out of Memory
```bash
# Solution: Use lighter models or mock mode
export BUG_AI_MOCK=1

# Or use smaller batch sizes
python3 batch_triage.py bugs.csv results.csv --batch-size 10
```

### Issue: Slow Performance
```bash
# Solutions:
# 1. Use mock mode for testing
BUG_AI_MOCK=1 streamlit run app.py

# 2. Warm up models (first request is slow)
curl http://localhost:8501

# 3. Use GPU if available (modify classifier.py device=-1 to device=0)
```

### Issue: Port Already in Use
```bash
# Solution: Use different port
streamlit run app.py --server.port 8502

# Or find and kill process
lsof -ti:8501 | xargs kill -9
```

---

## Next Steps

### Learn More
- 📖 Read [FEATURES.md](FEATURES.md) for detailed feature descriptions
- 📚 Check [API.md](API.md) for API documentation
- 📋 Review [README.md](README.md) for complete documentation

### Customize
- Edit `src/categories.py` to change default labels
- Modify `src/assignment.py` to customize team mappings
- Update `config.py` to change default settings

### Integrate
- Connect to issue tracker (Jira, GitHub, etc.)
- Set up CI/CD pipeline for automated triage
- Build API wrapper for programmatic access
- Add webhooks for real-time classification

### Deploy
- Use Docker for production deployment
- Set up monitoring and alerting
- Configure log aggregation
- Implement rate limiting

---

## Example Workflows

### Workflow 1: Daily Triage
```bash
# Morning routine:
# 1. Export new bugs from issue tracker
./export_bugs.sh > new_bugs.csv

# 2. Run classification
python3 batch_triage.py new_bugs.csv triaged_bugs.csv

# 3. Review results
open triaged_bugs.csv

# 4. Import back to issue tracker
./import_triaged.sh triaged_bugs.csv
```

### Workflow 2: On-Demand Classification
```bash
# When bug is reported:
# 1. Open web UI
# 2. Paste description
# 3. Get instant classification
# 4. Copy category and priority to issue tracker
```

### Workflow 3: Weekly Analysis
```bash
# End of week:
# 1. Open Analytics Dashboard
# 2. Review category distribution
# 3. Export history
# 4. Generate report for management
```

---

## Tips for Success

1. **Start Small**: Begin with single bug mode, then batch
2. **Use Mock Mode**: Test workflows before loading real models
3. **Build History**: Process bugs regularly to improve duplicate detection
4. **Review Results**: Validate classifications and adjust thresholds
5. **Customize Labels**: Match categories to your product architecture
6. **Train Team**: Teach developers to write clear bug descriptions
7. **Monitor Performance**: Track accuracy and adjust as needed
8. **Iterate**: Continuously improve based on feedback

---

## Support & Resources

- **GitHub Issues**: Report bugs or request features
- **Documentation**: Read API.md and FEATURES.md
- **Tests**: Check tests/ directory for usage examples
- **Models**: Hugging Face model cards for details

---

## Quick Reference

### Common Commands
```bash
# Web UI
streamlit run app.py

# Batch processing
python3 batch_triage.py input.csv output.csv

# Mock mode
BUG_AI_MOCK=1 python3 batch_triage.py input.csv output.csv

# Tests
python3 -m unittest discover tests/

# Docker
docker build -t bug-ai .
docker run -p 8501:8501 bug-ai
```

### File Locations
```
app.py              - Web UI
batch_triage.py     - CLI tool
config.py           - Configuration
src/                - Core modules
tests/              - Unit tests
data/               - Sample data
logs/               - Log files
```

---

**Ready to classify some bugs? Start here:** `streamlit run app.py` 🚀
