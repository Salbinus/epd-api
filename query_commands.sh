#!/bin/bash
# Shell script with curl commands to query the API for Gipsfaserplatte
# 
# Usage:
#   ./query_commands.sh [BASE_URL] [TOKEN]
#   
# Examples:
#   ./query_commands.sh http://localhost:8091
#   ./query_commands.sh https://your-api-server.com/Node YOUR_TOKEN
#
# Note: The API typically runs on paths like /Node or /DB
# Common examples from docs:
#   - http://localhost:8091/Node
#   - http://lci.acme.com/DB
#   - http://lcdn.thinkstep.com/Node

BASE_URL="${1:-http://localhost:8091/Node}"  # Default from docs examples
TOKEN="${2:-}"  # Optional auth token

echo "========================================"
echo "Querying API for: Gipsfaserplatte"
echo "Base URL: $BASE_URL"
echo "========================================"

# Set headers first (needed for discovery)
HEADERS=(-H "Accept: application/json")
if [ -n "$TOKEN" ]; then
    HEADERS+=(-H "Authorization: Bearer $TOKEN")
fi

# First, try to discover the actual base URL from nodeinfo
echo ""
echo "0. Discovering API base URL from /nodeinfo:"
echo "-----------------------------------"
DISCOVERED_URL=$(curl -s "${HEADERS[@]}" "$BASE_URL/nodeinfo?format=JSON" 2>/dev/null | \
    jq -r '.baseURL // empty' 2>/dev/null)

if [ -n "$DISCOVERED_URL" ] && [ "$DISCOVERED_URL" != "null" ] && [ -n "$DISCOVERED_URL" ]; then
    echo "   ✅ Discovered base URL: $DISCOVERED_URL"
    BASE_URL="$DISCOVERED_URL"
    echo "   Using: $BASE_URL"
else
    echo "   ⚠️  Could not auto-discover, using provided: $BASE_URL"
fi

echo ""
echo "1. Search flows (products) by name:"
echo "-----------------------------------"
curl -s "${HEADERS[@]}" \
    "$BASE_URL/flows?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100" \
    | jq '.' || cat

echo ""
echo ""
echo "2. Get vendor-specific products:"
echo "-----------------------------------"
curl -s "${HEADERS[@]}" \
    "$BASE_URL/flows/products/?type=specific&format=JSON&pageSize=100" \
    | jq '.' || cat

echo ""
echo ""
echo "3. Search processes (EPDs) by name:"
echo "-----------------------------------"
curl -s "${HEADERS[@]}" \
    "$BASE_URL/processes?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100" \
    | jq '.' || cat

echo ""
echo ""
echo "4. Try alternative search terms:"
echo "-----------------------------------"
for term in "Gipsfaser" "gypsum fiber" "gypsum fibre"; do
    echo "   Searching: $term"
    curl -s "${HEADERS[@]}" \
        "$BASE_URL/flows?search=true&name=$term&format=JSON&pageSize=10" \
        | jq -r '.dataSetList["@totalSize"] // "No results"' 2>/dev/null || echo "   No results"
done

echo ""
echo ""
echo "========================================"
echo "Complete!"
echo ""
echo "Example: To get details for a specific flow UUID:"
echo "  curl ${HEADERS[@]} \"$BASE_URL/flows/{uuid}?format=JSON&view=detail\" | jq '.'"
echo "========================================"

