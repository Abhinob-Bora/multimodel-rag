#!/bin/bash
# Start Streamlit frontend

cd "$(dirname "$0")/.."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Set API URL
export API_BASE_URL=http://localhost:8000

echo "🎨 Starting Streamlit frontend..."
echo "   API Base: $API_BASE_URL"
echo ""
echo "🌐 Streamlit will open at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop"
echo ""

streamlit run apps/streamlit/Home.py --server.port 8501

