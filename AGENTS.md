# Entity Resolution Agent - Setup and Usage

## Build Status: ✅ COMPLETE

## 📁 Files Created

| File | Purpose |
|------|---------|
| app/main.py | Streamlit UI with data upload, analysis, and export |
| app/agent.py | LLM-powered agent using Qwen 3.5 9b via Ollama |
| requirements.txt | Python dependencies (streamlit, pandas, rapidfuzz, langchain) |
| Dockerfile | Docker image for Streamlit app |
| docker-compose.yml | Orchestration (Ollama + Streamlit) |
| README.md | Setup guide and documentation |
| .env.example | Environment variables template |
| data/sample_banking_data.csv | Fictional banking dataset |
| .gitignore | Git ignore patterns |

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/<user>/entity-resolution-agent
cd entity-resolution-agent
```

### 2. Setup Environment
```bash
cp .env.example .env
# Edit .env and add:
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen:0.5b
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt  # or: docker-compose up
```

### 4. Run Application

#### Option A: Python/Streamlit
```bash
streamlit run app/main.py
```

#### Option B: Docker Compose (Recommended)
```bash
docker-compose build
docker-compose up -d
```

### 5. Access UI
Open browser to:
- Streamlit App: http://localhost:8501
- Ollama Service: http://localhost:11434

---

## 📊 What You Get

### Features
- **LLM Reasoning**: Qwen explains merge decisions
- **Fuzzy Matching**: RapidFuzz with 0.85 default threshold
- **Database Export**: CSV → BigQuery → AWS S3
- **Audit Logging**: JSONL file with reasoning
- **Banking Focus**: KYC, account matching patterns

### Data Demo
Sample banking dataset includes:
- Customer KYC records (Name, SSN, Account #)
- Intentional duplicates with variations
- Email aliases, address formatting issues

---

## 🧠 Architecture

```
┌─────────────────────────────────────────────┐
│           Streamlit UI (8501)               │
│  - Upload CSV/Excel                          │
│  - Dashboard metrics                         │
│  - Export controls                           │
└─────────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────────┐
│          EntityResolutionAgent               │
│  - Schema analysis                           │
│  - Key identification (SSN, Name, etc)       │
│  - RapidFuzz matching                        │
│  - Merge logic                               │
└─────────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────────┐
│            Ollama (11434)                   │
│  - Qwen 3.5 9b OR qwen:0.5b                  │
│  - Chain-of-thought prompts                   │
└─────────────────────────────────────────────┘
```

---

## 🛠️ Configuration

### Environment Variables (.env)

```env
# OLLAMA MODEL
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen:0.5b

# DEDUPLICATION SETTINGS
ENTITY_RESOLUTION_THRESHOLD=0.85
MIN_CONFIDENCE_FOR_AUTO_MERGE=0.90

# DATABASE EXPORT (Optional)
BIGQUERY_PROJECT_ID=your-project
AWS_S3_BUCKET_NAME=your-bucket

# AUDIT LOGGING
AUDIT_LOG_PATH=./logs/audit_logs.jsonl
```

---

## 🎯 Development Workflow

### Run Tests
```bash
pytest tests/ -v
```

### Lint & Format
```bash
ruff check app/          # Run linter
ruff format app/         # Format code
```

### Type Checking
```bash
mypy app/                    # Static type checking
```

### Generate Sample Data
```bash
python -c "from app.agent import EntityResolutionAgent; agent = EntityResolutionAgent(); agent.generate_sample_banking_data(100).to_csv('data/sample_banking_data.csv', index=False)"
```

---

## 📝 Key Conventions

### Do's
- ✅ Use `.env` for all configuration (never commit secrets)
- ✅ Ask clarifying questions if data format is unclear
- ✅ Explain reasoning before running deduplication tool
- ✅ Never delete data without audit trail

### Don'ts
- ❌ Don't bypass Python deduplication tool
- ❌ Don't permanently delete conflicting data without logging
- ❌ Don't use internal token generation for large datasets

---

## 🧪 Testing

Run integration tests:
```bash
# Test dependencies
pip install pytest pytest-cov

# Run suite
pytest --cov=app/ -v
```

---

## 📄 License

MIT License

---

## 📞 Support

GitHub Issues: https://github.com/<user>/entity-resolution-agent/issues
