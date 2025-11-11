# Plagiarism Detection API

A machine learning-powered plagiarism detection system with Flask API, Streamlit UI, and Kong API Gateway for enterprise-grade rate limiting and request management.

## 🎯 Overview

This application detects plagiarism between text documents using TF-IDF vectorization and cosine similarity, then uses a trained ML model to predict plagiarism probability. 

## ✨ Features

- **ML-Based Detection**: TF-IDF vectorization + cosine similarity + logistic regression
- **Text Highlighting**: Visual identification of matching content
- **RESTful API**: Flask backend with JSON responses
- **Interactive UI**: Streamlit web interface
- **Kong API Gateway**:
  - Rate limiting: 10 req/min, 100 req/hour
  - Request size limiting: 10MB max
  - Response headers with rate limit info
- **Dockerized**: Complete containerized deployment

## � Structure

```
plagiarism_app/
├── flask_api/
│   ├── app.py                 # API endpoints
│   ├── utils.py               # Similarity & highlighting utilities
│   ├── model.py               # Model training script
│   └── plagiarism_model.pkl   # Trained model
├── streamlit_app/
│   └── app.py                 # Web UI
├── sample_data/
│   ├── original.txt
│   └── submission.txt
├── docker-compose.yml         # Kong + Flask orchestration
├── Dockerfile                 # Flask containerization
├── configure-kong.sh          # Kong setup script
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Option 1: Local Development

```bash
# Install dependencies
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run Flask API
python flask_api/app.py
```

API available at: `http://localhost:5000`

**Test it:**
```bash
curl -X POST http://localhost:5000/check \
  -F "original=@sample_data/original.txt" \
  -F "submission=@sample_data/submission.txt"
```

### Option 2: With Streamlit UI

```bash
# Terminal 1: Start Flask API
python flask_api/app.py

# Terminal 2: Start Streamlit
streamlit run streamlit_app/app.py
```

UI available at: `http://localhost:8501`

### Option 3: Production with Kong Gateway

```bash
# Start all services
docker-compose up -d

# Wait for initialization (~30s)
sleep 30

# Configure Kong
chmod +x configure-kong.sh
./configure-kong.sh
```

Gateway available at: `http://localhost:8000/api/plagiarism`

**Test with Kong:**
```bash
curl -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@sample_data/original.txt" \
  -F "submission=@sample_data/submission.txt" \
  -v
```

## 📡 API Reference

### `GET /`
Health check and API information.

### `POST /check`
Analyze plagiarism between two documents.

**Request:**
- `original` (file): Original document
- `submission` (file): Document to check

**Response:**
```json
{
  "similarity_score": 0.6367,
  "plagiarized": true,
  "probability": 0.5332,
  "highlighted_original": "<mark>matching text</mark>...",
  "highlighted_submission": "<mark>matching text</mark>..."
}
```

## 🧪 Testing Kong Features

### Rate Limiting Test
```bash
# Send 15 requests (exceeds 10/min limit)
for i in {1..15}; do
  echo "Request $i"
  curl -X POST http://localhost:8000/api/plagiarism/check \
    -F "original=@sample_data/original.txt" \
    -F "submission=@sample_data/submission.txt" \
    -w "\nStatus: %{http_code}\n"
done
```

**Expected:** After 10 requests → `429 Too Many Requests`

### Request Size Limiting Test
```bash
# Create 11MB file (exceeds 10MB limit)
dd if=/dev/zero of=large.txt bs=1M count=11

# Try to upload
curl -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@large.txt" \
  -F "submission=@sample_data/submission.txt"
```

**Expected:** `413 Payload Too Large`

### Check Rate Limit Headers
```bash
curl -I -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@sample_data/original.txt" \
  -F "submission=@sample_data/submission.txt"
```

**Headers:**
- `X-RateLimit-Limit-Minute: 10`
- `X-RateLimit-Remaining-Minute: 9`

## ⚙️ Configuration

### Modify Rate Limits

Edit `configure-kong.sh`:
```bash
--data "config.minute=20" \      # 20 req/min
--data "config.hour=500"          # 500 req/hour
```

### Modify Size Limit

Edit `configure-kong.sh`:
```bash
--data "config.allowed_payload_size=20"  # 20MB
```

Then reconfigure:
```bash
docker-compose restart kong
./configure-kong.sh
```

## 🐳 Docker Management

```bash
# Start
docker-compose up -d

# Stop
docker-compose down

# Logs
docker-compose logs -f

# Status
docker-compose ps

# Clean restart
docker-compose down -v && docker-compose up -d
```

## 🔍 Service Ports

| Service | Port | Purpose |
|---------|------|---------|
| Flask API | 5000 | Direct API (dev) |
| Streamlit | 8501 | Web UI |
| Kong Proxy | 8000 | API Gateway (prod) |
| Kong Admin | 8001 | Kong management |
| PostgreSQL | 5432 | Kong database |

## 🛠️ Kong Admin API

```bash
# View all services
curl http://localhost:8001/services

# View routes
curl http://localhost:8001/routes

# View plugins
curl http://localhost:8001/plugins

# Update rate limit
PLUGIN_ID=$(curl -s http://localhost:8001/plugins | jq -r '.data[] | select(.name=="rate-limiting") | .id')
curl -X PATCH http://localhost:8001/plugins/$PLUGIN_ID \
  --data "config.minute=20"
```

## � Troubleshooting

**Port 5000 in use:**
```bash
lsof -i :5000
kill -9 <PID>
```

**Kong not responding:**
```bash
curl http://localhost:8001/status
docker logs kong-gateway
docker-compose restart kong
```

**Empty vocabulary error:**
Ensure text files contain actual content (not empty).

## 📚 Tech Stack

- **Backend**: Flask, scikit-learn, joblib
- **Frontend**: Streamlit
- **Gateway**: Kong API Gateway
- **Database**: PostgreSQL (Kong)
- **Containerization**: Docker, Docker Compose

## � Documentation

- [KONG_SETUP.md](KONG_SETUP.md) - Detailed Kong configuration
- [Flask Docs](https://flask.palletsprojects.com/)
- [Kong Docs](https://docs.konghq.com/)
- [Streamlit Docs](https://docs.streamlit.io/)

## 👤 Author

**Neha Avalur**  
Email: neha.avalur@gmail.com

## 📄 License

Educational use only.
