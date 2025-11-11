#!/bin/bash
# Script to configure Kong API Gateway with rate limiting and request size limiting

echo "==========================================="
echo "Configuring Kong API Gateway"
echo "==========================================="
echo ""

# Wait for Kong to be ready
echo "⏳ Waiting for Kong to be ready..."
sleep 5

# Check Kong status
echo "✓ Checking Kong status..."
curl -s http://localhost:8001/status > /dev/null
if [ $? -eq 0 ]; then
    echo "✓ Kong is ready!"
else
    echo "✗ Kong is not responding. Please check if Kong is running."
    exit 1
fi

echo ""
echo "1️⃣  Creating Service: plagiarism-api"
echo "-------------------------------------------"
curl -i -X POST http://localhost:8001/services/ \
  --data name=plagiarism-api \
  --data url=http://flask-api:5000

echo ""
echo ""
echo "2️⃣  Creating Route: /api/plagiarism"
echo "-------------------------------------------"
curl -i -X POST http://localhost:8001/services/plagiarism-api/routes \
  --data "paths[]=/api/plagiarism" \
  --data "name=plagiarism-route"

echo ""
echo ""
echo "3️⃣  Enabling Rate Limiting Plugin"
echo "-------------------------------------------"
echo "   Limits: 10 requests/minute, 100 requests/hour"
curl -i -X POST http://localhost:8001/services/plagiarism-api/plugins \
  --data "name=rate-limiting" \
  --data "config.minute=10" \
  --data "config.hour=100" \
  --data "config.policy=local"

echo ""
echo ""
echo "4️⃣  Enabling Request Size Limiting Plugin"
echo "-------------------------------------------"
echo "   Maximum request size: 10MB"
curl -i -X POST http://localhost:8001/services/plagiarism-api/plugins \
  --data "name=request-size-limiting" \
  --data "config.allowed_payload_size=10"

echo ""
echo ""
echo "==========================================="
echo "✅ Kong Configuration Completed!"
echo "==========================================="
echo ""
echo "📊 Configuration Summary:"
echo "  • Service: plagiarism-api → http://flask-api:5000"
echo "  • Route: /api/plagiarism"
echo "  • Rate Limit: 10 req/min, 100 req/hour"
echo "  • Max Request Size: 10MB"
echo ""
echo "🚀 API Gateway is now available at:"
echo "   http://localhost:8000/api/plagiarism/check"
echo ""
echo "🧪 Test with:"
echo "   curl -X POST http://localhost:8000/api/plagiarism/check \\"
echo "     -F 'original=@sample_data/original.txt' \\"
echo "     -F 'submission=@sample_data/submission.txt'"
echo ""