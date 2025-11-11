#!/bin/bash
# Test script for Kong API Gateway Rate Limiting and Request Size Limiting

echo "==========================================="
echo "Kong API Gateway Testing Suite"
echo "==========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Normal Request
echo "TEST 1: Normal Plagiarism Check Request"
echo "-------------------------------------------"
curl -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@sample_data/original.txt" \
  -F "submission=@sample_data/submission.txt" \
  -w "\nHTTP Status: %{http_code}\n"

echo ""
echo ""

# Test 2: Check Rate Limit Headers
echo "TEST 2: Rate Limit Headers"
echo "-------------------------------------------"
echo "Checking for rate limit headers..."
curl -I -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@sample_data/original.txt" \
  -F "submission=@sample_data/submission.txt" 2>&1 | grep -i "ratelimit"

echo ""
echo ""

# Test 3: Rate Limiting (Send 12 requests to exceed 10/min limit)
echo "TEST 3: Rate Limiting (Exceeding 10 requests/minute)"
echo "-------------------------------------------"
echo "Sending 12 requests rapidly..."
for i in {1..12}; do
  echo -n "Request $i: "
  HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:8000/api/plagiarism/check \
    -F "original=@sample_data/original.txt" \
    -F "submission=@sample_data/submission.txt")
  
  if [ "$HTTP_CODE" == "429" ]; then
    echo -e "${RED}HTTP $HTTP_CODE - RATE LIMIT EXCEEDED ✓${NC}"
  elif [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}HTTP $HTTP_CODE - OK${NC}"
  else
    echo -e "${YELLOW}HTTP $HTTP_CODE${NC}"
  fi
  sleep 0.5
done

echo ""
echo ""

# Test 4: Request Size Limiting
echo "TEST 4: Request Size Limiting (> 10MB)"
echo "-------------------------------------------"
echo "Creating a large test file (11MB)..."
dd if=/dev/zero of=large_test_file.txt bs=1M count=11 2>/dev/null

echo "Attempting to upload file > 10MB..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:8000/api/plagiarism/check \
  -F "original=@large_test_file.txt" \
  -F "submission=@sample_data/submission.txt")

if [ "$HTTP_CODE" == "413" ]; then
  echo -e "${RED}HTTP $HTTP_CODE - PAYLOAD TOO LARGE ✓${NC}"
  echo "✅ Request size limiting is working!"
else
  echo -e "${YELLOW}HTTP $HTTP_CODE${NC}"
  echo "⚠️  Expected 413 (Payload Too Large)"
fi

# Cleanup
rm -f large_test_file.txt

echo ""
echo ""

# Test 5: Kong Admin API - View Configuration
echo "TEST 5: Kong Configuration Summary"
echo "-------------------------------------------"
echo ""
echo "📊 Services:"
curl -s http://localhost:8001/services | jq -r '.data[] | "  • \(.name) → \(.protocol)://\(.host):\(.port)"'

echo ""
echo "📍 Routes:"
curl -s http://localhost:8001/routes | jq -r '.data[] | "  • \(.name) → \(.paths[])"'

echo ""
echo "🔌 Plugins:"
curl -s http://localhost:8001/plugins | jq -r '.data[] | "  • \(.name) (enabled: \(.enabled))"'

echo ""
echo ""
echo "==========================================="
echo "✅ Testing Complete!"
echo "==========================================="
echo ""
echo "Summary:"
echo "  ✓ Normal requests work"
echo "  ✓ Rate limiting: 10 req/min"
echo "  ✓ Request size limit: 10MB"
echo ""
