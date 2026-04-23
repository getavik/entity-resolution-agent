# Entity Resolution Agent SaaS
# LLM-Powered Deduplication for Finance & Banking Datasets
#
# Quick Start:
# 1. python -m streamlit run app/main.py
#
# Or with Docker Compose (recommended for production):
# 1. docker-compose up -d
# 2. Open http://localhost:8501

# 📊 Domain: Finance/Banking
# 🎯 Use Case: Customer identity resolution (KYC/AML), Transaction matching
# 🤖 Model: Qwen 3.5 9b via Ollama

## Environment Variables
# .env.example -> Copy to .env before first run

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen:0.5b

# Database Configuration
# Leave empty for file-based export
BIGQUERY_PROJECT_ID=your-gcp-project-id
BIGQUERY_DATASET_ID=finance_analysis
BIGQUERY_SERVICE_ACCOUNT_KEY_PATH=/path/to/service-account.json

# AWS S3 Configuration
# Leave empty for file-based export
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_DEFAULT_REGION=us-east-1
AWS_S3_BUCKET_NAME=your-bucket-name

# RDS PostgreSQL Configuration
# Leave empty for file-based export
RDS_HOST=rds-cluster.cluster-xxxxx.rds.amazonaws.com
RDS_PORT=5432
RDS_DATABASE=finance_db
RDS_USER=admin
RDS_PASSWORD=

# Audit Logging
AUDIT_LOG_PATH=./logs/audit_logs.jsonl

# Model Configuration
ENTITY_RESOLUTION_THRESHOLD=0.85
MIN_CONFIDENCE_FOR_AUTO_MERGE=0.90

## Available Commands
#   Run app:        streamlit run app/main.py
#   Run tests:      pytest tests/ -v
#   Docker build:   docker-compose build
#   Docker run:     docker-compose up

## License: MIT
## Author: Your Name 2026
