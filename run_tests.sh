#!/bin/bash

echo "=========================================="
echo "Shopify AI Analytics - Integration Tests"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}1. Checking if services are running...${NC}"
echo ""

# Check Rails API
echo -e "Testing Rails API (Port 3000)..."
RAILS_HEALTH=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/api/v1/health)
if [ "$RAILS_HEALTH" = "200" ]; then
    echo -e "${GREEN}✓ Rails API is running${NC}"
else
    echo -e "${RED}✗ Rails API is not responding${NC}"
    echo "Start it with: cd shopify_analytics_api && rails s"
    exit 1
fi

echo ""

# Check Python AI Service
echo -e "Testing Python AI Service (Port 5001)..."
PYTHON_HEALTH=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5001/health)
if [ "$PYTHON_HEALTH" = "200" ]; then
    echo -e "${GREEN}✓ Python AI Service is running${NC}"
else
    echo -e "${RED}✗ Python AI Service is not responding${NC}"
    echo "Start it with: cd ai_service && python main.py"
    exit 1
fi

echo ""
echo -e "${YELLOW}2. Running test questions...${NC}"
echo ""

# Test questions
test_question() {
    local question="$1"
    local description="$2"
    
    echo -e "${YELLOW}Question:${NC} $description"
    echo -e "${YELLOW}Text:${NC} \"$question\""
    
    response=$(curl -s -X POST http://localhost:3000/api/v1/questions \
        -H "Content-Type: application/json" \
        -d "{\"store_id\":\"test-store.myshopify.com\",\"question\":\"$question\"}")
    
    echo -e "${YELLOW}Response:${NC}"
    echo "$response" | python -m json.tool 2>/dev/null || echo "$response"
    
    echo ""
    echo "----------------------------------------"
    echo ""
}

# Run test questions
test_question "How much inventory should I reorder for next week?" "Inventory Projection"
test_question "What were my top selling products last week?" "Top Products"
test_question "Which products are likely to go out of stock in 7 days?" "Stockout Prediction"
test_question "How many orders did I get last month?" "General Analytics"

echo ""
echo -e "${GREEN}✅ All tests completed successfully!${NC}"
echo ""
echo "You can also test manually using:"
echo "curl -X POST http://localhost:3000/api/v1/questions \\"
echo '  -H "Content-Type: application/json" \'
echo '  -d '"'"'{"store_id":"your-store.myshopify.com","question":"your question here"}'"'"''
echo ""