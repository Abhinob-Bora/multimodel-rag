#!/bin/bash
# Quick validation script - tests API health and config

cd "$(dirname "$0")/.."

API_URL="${1:-http://localhost:8000}"

echo "🔍 Quick System Validation"
echo "API URL: $API_URL"
echo ""

echo "1. Health Check..."
HEALTH=$(curl -s "$API_URL/healthz" 2>/dev/null)
if [ $? -eq 0 ] && echo "$HEALTH" | grep -q "ok"; then
    echo "   ✅ API is running"
    echo "   Response: $HEALTH"
else
    echo "   ❌ API not responding"
    echo "   Start with: ./scripts/start_backend.sh"
    exit 1
fi

echo ""
echo "2. Configuration Check..."
CONFIG=$(curl -s "$API_URL/config/summary" 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "$CONFIG" | python3 -m json.tool 2>/dev/null || echo "$CONFIG"
    
    # Check if all keys are present
    if echo "$CONFIG" | grep -q '"deepgram": true' && \
       echo "$CONFIG" | grep -q '"pinecone": true' && \
       echo "$CONFIG" | grep -q '"serper": true' && \
       echo "$CONFIG" | grep -q '"groq": true'; then
        echo "   ✅ All API keys configured"
    else
        echo "   ⚠️  Some API keys missing"
    fi
else
    echo "   ❌ Config check failed"
fi

echo ""
echo "✅ Quick validation complete!"

