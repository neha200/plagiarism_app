# Kong API Gateway Setup & Testing Guide

## 🚀 Step-by-Step Instructions

### Step 1: Start Kong Services

```bash
cd "/Users/venkataneha.avalur/Documents/personal-Neha/Neha Assignments/API Based Products Assignment/plagiarism_app"

# Start all services (Kong, PostgreSQL, Flask API)
docker-compose up -d

# This will download images first time (~500MB) - wait 5-10 minutes
# Watch the progress:
docker-compose logs -f
```

### Step 2: Wait for Services to be Ready

```bash
# Check service status (wait until all are "healthy" or "running")
docker-compose ps

# You should see:
# - kong-database (healthy)
# - kong-gateway (healthy)
# - flask-plagiarism-api (healthy)
# - kong-migration (exited - this is normal)
```

### Step 3: Configure Kong with Rate Limiting & Request Size Limiting

```bash
# Run the configuration script
./configure-kong.sh

# This will:
# ✓ Create service pointing to Flask API
# ✓ Create route /api/plagiarism
# ✓ Enable rate limiting: 10 req/min, 100 req/hour
# ✓ Enable request size limiting: 10MB max
```

### Step 4: Test the Setup

#### Test 1: Normal Request
```bash
curl -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@sample_data/original.txt" \
  -F "submission=@sample_data/submission.txt"
```

**Expected Result:**
```json
{
  "similarity_score": 0.6367,
  "plagiarized": true,
  "probability": 0.5332,
  "highlighted_original": "...",
  "highlighted_submission": "..."
}
```

#### Test 2: Rate Limit Headers
```bash
curl -I -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@sample_data/original.txt" \
  -F "submission=@sample_data/submission.txt" | grep -i ratelimit
```

**Expected Headers:**
```
X-RateLimit-Limit-Minute: 10
X-RateLimit-Remaining-Minute: 9
RateLimit-Limit: 10
RateLimit-Remaining: 9
```

#### Test 3: Rate Limiting (Automated Test)
```bash
# Run the comprehensive test script
./test-kong.sh
```

This will test:
- ✅ Normal requests
- ✅ Rate limit headers
- ✅ Exceeding rate limit (should get 429 after 10 requests)
- ✅ Request size limit (should get 413 for files > 10MB)
- ✅ Kong configuration summary

#### Test 4: Manual Rate Limit Test
```bash
# Send 12 requests quickly (exceeds 10/min limit)
for i in {1..12}; do
  echo "Request $i:"
  curl -X POST http://localhost:8000/api/plagiarism/check \
    -F "original=@sample_data/original.txt" \
    -F "submission=@sample_data/submission.txt" \
    -w "\nHTTP: %{http_code}\n\n"
  sleep 0.5
done
```

**Expected:** Requests 1-10 succeed (HTTP 200), requests 11-12 fail with HTTP 429 (Too Many Requests)

#### Test 5: Request Size Limit
```bash
# Create a large file (11MB - exceeds 10MB limit)
dd if=/dev/zero of=large_file.txt bs=1M count=11

# Try to upload it
curl -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@large_file.txt" \
  -F "submission=@sample_data/submission.txt" \
  -w "\nHTTP: %{http_code}\n"

# Cleanup
rm large_file.txt
```

**Expected:** HTTP 413 (Payload Too Large)

## 📊 Kong Admin API Commands

### View All Services
```bash
curl http://localhost:8001/services | jq
```

### View All Routes
```bash
curl http://localhost:8001/routes | jq
```

### View All Plugins
```bash
curl http://localhost:8001/plugins | jq
```

### View Rate Limiting Plugin Details
```bash
curl http://localhost:8001/plugins | jq '.data[] | select(.name=="rate-limiting")'
```

### Update Rate Limits
```bash
# Get plugin ID
PLUGIN_ID=$(curl -s http://localhost:8001/plugins | jq -r '.data[] | select(.name=="rate-limiting") | .id')

# Update to 20 req/min, 200 req/hour
curl -X PATCH http://localhost:8001/plugins/$PLUGIN_ID \
  --data "config.minute=20" \
  --data "config.hour=200"
```

## 🔧 Troubleshooting

### Services not starting
```bash
# Check logs
docker-compose logs kong-gateway
docker-compose logs flask-api
docker-compose logs kong-database

# Restart services
docker-compose restart
```

### Port conflicts
```bash
# Check if ports are in use
lsof -i :5000  # Flask
lsof -i :8000  # Kong Proxy
lsof -i :8001  # Kong Admin
lsof -i :5432  # PostgreSQL

# Kill processes if needed
kill -9 <PID>
```

### Reset everything
```bash
# Stop and remove all containers and volumes
docker-compose down -v

# Start fresh
docker-compose up -d
sleep 30
./configure-kong.sh
```

### Check Kong health
```bash
curl http://localhost:8001/status
```

## 📈 Expected Results Summary

| Test | Expected Result |
|------|----------------|
| Normal request | HTTP 200 with JSON response |
| Rate limit headers | Shows 10/min, 100/hour limits |
| 11th request in 1 min | HTTP 429 (Too Many Requests) |
| File > 10MB | HTTP 413 (Payload Too Large) |
| Kong status | Returns health metrics |

## 🎯 Configuration Summary

- **Kong Proxy**: http://localhost:8000 (use this for API calls)
- **Kong Admin**: http://localhost:8001 (management)
- **Flask API**: http://localhost:5001 (direct access - not recommended)
- **Service Name**: plagiarism-api
- **Route Path**: /api/plagiarism
- **Rate Limit**: 10 requests/minute, 100 requests/hour
- **Size Limit**: 10MB maximum payload
- **Policy**: Local (in-memory)

## 📝 Notes

1. First time setup downloads ~500MB of Docker images
2. Services take ~30 seconds to start after images are downloaded
3. Kong migration container exits after completion - this is normal
4. Rate limits reset every minute
5. Request size limit applies to total payload size

## ✅ Success Criteria

✓ Docker containers running (check with `docker-compose ps`)
✓ Kong status returns healthy (check with `curl http://localhost:8001/status`)
✓ Normal requests return HTTP 200
✓ 11th request returns HTTP 429
✓ Large files return HTTP 413
✓ Rate limit headers present in responses
