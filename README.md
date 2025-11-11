# Plagiarism Detection API

A machine learning-powered plagiarism detection system with Flask API, Streamlit UI, and Kong API Gateway for enterprise-grade rate limiting and request management.

## 🎯 Overview

This application detects plagiarism between text documents using TF-IDF vectorization and cosine similarity, then uses a trained ML model to predict plagiarism probability. It includes Kong API Gateway integration for production-ready rate limiting and request size control.

## ✨ Features

- **ML-Based Detection**: TF-IDF vectorization + cosine similarity + logistic regression
- **Text Highlighting**: Visual identification of matching content
- **RESTful API**: Flask backend with JSON responses
- **Interactive UI**: Streamlit web interface
- **Kong API Gateway**:
  - Rate limiting: 10 req/min, 100 req/hour
  - Request size limiting: 10MB max
  - Response headers with rate limit info
- **Rate Limiting Algorithms**: Custom implementations of Token Bucket and Leaky Bucket
- **Dockerized**: Complete containerized deployment

## 📁 Structure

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
│   ├── original.txt           # Sample original document
│   └── submission.txt         # Sample submission
├── Rate Limiting Algorithms/
│   ├── token_bucket.py        # Token Bucket implementation
│   ├── leaky_bucket.py        # Leaky Bucket implementation
│   ├── rate_limiter_comparison.py  # Algorithm comparison
│   ├── RATE_LIMITING_README.md     # Algorithms documentation
│   └── RATE_LIMITING_SUMMARY.md    # Quick reference
├── docker-compose.yml         # Kong + Flask orchestration
├── Dockerfile                 # Flask containerization
├── configure-kong.sh          # Kong setup script (rate & size limits)
├── test-kong.sh               # Automated testing script
├── KONG_QUICKSTART.md         # Detailed Kong setup guide
├── requirements.txt           # Python dependencies
└── README.md                  # This file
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
# 1. Start all services (Kong, PostgreSQL, Flask API)
docker-compose up -d

# 2. Wait for services to be ready (~60 seconds for first time)
# Check status with: docker-compose ps
# All services should show "healthy" or "running"

# 3. Configure Kong (creates service, route, and enables plugins)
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

**Run automated tests:**
```bash
# Comprehensive test suite for rate limiting and size limiting
chmod +x test-kong.sh
./test-kong.sh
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

### Automated Testing Suite
```bash
# Run comprehensive tests (recommended)
./test-kong.sh
```

This script automatically tests:
- ✅ Normal plagiarism check requests
- ✅ Rate limit headers presence
- ✅ Rate limiting enforcement (sends 12 requests to exceed 10/min limit)
- ✅ Request size limiting (tests with 11MB file)
- ✅ Kong configuration verification

### Manual Rate Limiting Test
```bash
# Send 12 requests (exceeds 10/min limit)
for i in {1..12}; do
  echo "Request $i"
  curl -X POST http://localhost:8000/api/plagiarism/check \
    -F "original=@sample_data/original.txt" \
    -F "submission=@sample_data/submission.txt" \
    -w "\nStatus: %{http_code}\n"
  sleep 0.5
done
```

**Expected:** Requests 1-10 succeed (200), requests 11-12 fail with `429 Too Many Requests`

### Manual Request Size Limiting Test
```bash
# Create 11MB file (exceeds 10MB limit)
dd if=/dev/zero of=large.txt bs=1M count=11

# Try to upload
curl -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@large.txt" \
  -F "submission=@sample_data/submission.txt" \
  -w "\nStatus: %{http_code}\n"

# Cleanup
rm large.txt
```

**Expected:** `413 Payload Too Large`

### Check Rate Limit Headers
```bash
curl -I -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@sample_data/original.txt" \
  -F "submission=@sample_data/submission.txt" | grep -i ratelimit
```

**Headers:**
- `X-RateLimit-Limit-Minute: 10`
- `X-RateLimit-Remaining-Minute: 9`
- `RateLimit-Limit: 10`
- `RateLimit-Remaining: 9`

## 🔄 Rate Limiting Algorithms

This project includes custom Python implementations of two popular rate limiting algorithms:

### Token Bucket Algorithm
Allows burst traffic while maintaining an average rate limit.

```bash
# Run demonstration
python token_bucket.py
```

**Features:**
- ✅ Allows bursts up to bucket capacity
- ✅ Continuous token refill at fixed rate
- ✅ Thread-safe for concurrent use
- ✅ Good for bursty traffic patterns

**Example:**
```python
from token_bucket import TokenBucket

limiter = TokenBucket(capacity=10, refill_rate=2.0)
if limiter.allow_request():
    # Process request
    pass
```

### Leaky Bucket Algorithm
Processes requests at a constant rate, smoothing out traffic.

```bash
# Run demonstration
python leaky_bucket.py
```

**Features:**
- ✅ Constant, predictable output rate
- ✅ Queue-based request handling
- ✅ Thread-safe for concurrent use
- ✅ Protects downstream services

**Example:**
```python
from leaky_bucket import LeakyBucket

limiter = LeakyBucket(capacity=5, leak_rate=2.0)
if limiter.allow_request():
    # Request queued
    pass
```

### Compare Algorithms
```bash
# Run side-by-side comparison
python rate_limiter_comparison.py
```

**See Also:**
- [RATE_LIMITING_README.md](RATE_LIMITING_README.md) - Complete documentation
- [RATE_LIMITING_SUMMARY.md](RATE_LIMITING_SUMMARY.md) - Quick reference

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
| Kong Proxy | 8000 | **API Gateway (use this in production)** |
| Kong Admin | 8001 | Kong management API |
| Flask API | 5001 | Direct API (development only) |
| Streamlit | 8501 | Web UI |
| PostgreSQL | 5432 | Kong database |

**Note:** Flask API is exposed on port 5001 when using Docker to avoid conflicts with local development.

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

## 🔧 Troubleshooting

**Services not starting:**
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs kong-gateway
docker-compose logs flask-api

# Restart all services
docker-compose restart
```

**Port conflicts:**
```bash
# Check if ports are in use
lsof -i :5000  # Flask
lsof -i :8000  # Kong Proxy
lsof -i :8001  # Kong Admin

# Kill processes if needed
kill -9 <PID>
```

**Kong not responding:**
```bash
# Check Kong health
curl http://localhost:8001/status

# View Kong logs
docker logs kong-gateway

# Restart Kong
docker-compose restart kong
```

**Reset everything:**
```bash
# Stop and remove all containers and volumes
docker-compose down -v

# Start fresh
docker-compose up -d
sleep 60
./configure-kong.sh
```

**Empty vocabulary error:**
Ensure text files contain actual content (not empty files).

**Images downloading slowly:**
First-time setup downloads ~500MB of Docker images. This may take 5-10 minutes depending on your internet connection.

## 📚 Tech Stack

- **Backend**: Flask, scikit-learn, joblib
- **Frontend**: Streamlit
- **Gateway**: Kong API Gateway
- **Database**: PostgreSQL (Kong)
- **Containerization**: Docker, Docker Compose
- **Rate Limiting**: Custom Token Bucket & Leaky Bucket algorithms

## 📖 Documentation

- [KONG_QUICKSTART.md](KONG_QUICKSTART.md) - Step-by-step Kong setup guide
- [KONG_SETUP.md](KONG_SETUP.md) - Detailed Kong configuration reference
- [RATE_LIMITING_README.md](RATE_LIMITING_README.md) - Token Bucket & Leaky Bucket documentation
- [RATE_LIMITING_SUMMARY.md](RATE_LIMITING_SUMMARY.md) - Rate limiting algorithms quick reference
- [Flask Docs](https://flask.palletsprojects.com/)
- [Kong Docs](https://docs.konghq.com/)
- [Streamlit Docs](https://docs.streamlit.io/)

## 🎯 Kong Configuration Summary

The `configure-kong.sh` script automatically sets up:

1. **Service**: `plagiarism-api` → Points to Flask API at `http://flask-api:5000`
2. **Route**: `/api/plagiarism` → Accessible at `http://localhost:8000/api/plagiarism`
3. **Rate Limiting Plugin**:
   - 10 requests per minute
   - 100 requests per hour
   - Policy: local (in-memory)
4. **Request Size Limiting Plugin**:
   - Maximum payload: 10MB
   - Applies to total request size including files

### Customizing Limits

Edit `configure-kong.sh` and modify these values:

```bash
# Rate limiting (line ~42)
--data "config.minute=10" \      # Change to desired req/min
--data "config.hour=100"         # Change to desired req/hour

# Request size limiting (line ~51)
--data "config.allowed_payload_size=10"  # Change to desired MB
```

Then reconfigure:
```bash
docker-compose restart kong
./configure-kong.sh
```

## 👤 Author

**Neha Avalur**  
Email: neha.avalur@gmail.com

## 📄 License

Educational use only.
