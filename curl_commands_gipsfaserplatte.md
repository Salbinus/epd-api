# cURL Commands for Querying "Gipsfaserplatte"

## ⚠️ IMPORTANT: Finding Your Actual API Endpoint

**The `http://localhost:8091/Node` is just an EXAMPLE from the documentation!**

You need to find your **actual** API endpoint. Here are your options:

### Option 1: You Have Access to a Deployed soda4LCA Server

If soda4LCA is already deployed somewhere (on a server, cloud, etc.), ask your administrator or check documentation for:
- The server URL (e.g., `https://epd-api.yourcompany.com`)
- The API path (typically `/Node` or `/DB`)

**Example:**
```bash
BASE_URL="https://your-actual-server.com/Node"  # Replace with real URL!
```

### Option 2: Check if You Can Discover It

Try common paths on a server you know:

```bash
# Try to find it on a known server
for path in "/Node" "/DB" "/api" ""; do
  curl -s "https://your-server.com${path}/nodeinfo?format=JSON" && echo "Found at: ${path}"
done
```

### Option 3: Run soda4LCA Locally

If you want to run it locally, you need to:
1. Install and configure soda4LCA server software
2. The default port might be 8091, 8080, or something else (check installation docs)
3. The path is typically `/Node` but can be configured

**This documentation doesn't include installation instructions** - you'd need the soda4LCA server installation/configuration docs for that.

---

## Complete Working Example (Copy & Paste Ready)

```bash
# ⚠️ REPLACE THIS with your actual API endpoint!
# Examples from docs (not guaranteed to work):
#   - http://localhost:8091/Node (if running locally)
#   - https://your-server.com/Node (if deployed remotely)
#   - https://your-server.com/DB (alternative path)

BASE_URL="https://your-actual-api-server.com/Node"

# Get authentication token (if authentication required)
TOKEN=$(curl -s "${BASE_URL}/authenticate/getToken?userName=YOUR_USER&password=YOUR_PASS")

# Search for Gipsfaserplatte
curl -H "Accept: application/json" \
     -H "Authorization: Bearer ${TOKEN}" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100"
```

## Prerequisites

**You need to know your actual API endpoint first!** The examples in this doc use placeholder URLs.

Set these variables once you have the real endpoint:
```bash
# Base URL - REPLACE with your actual soda4LCA API endpoint
# Examples from documentation (these are just examples, not defaults):
#   - http://localhost:8091/Node (if you have soda4LCA running locally)
#   - https://your-production-server.com/Node
#   - http://your-server.com/DB
BASE_URL="https://your-actual-api-endpoint.com/Node"

# Optional: Authentication token (obtain via /authenticate/getToken)
TOKEN="your-token-here"
```

## Step 0: Discover Base URL (Optional but Recommended)

```bash
# Get node info to discover the actual base URL
curl -H "Accept: application/json" \
  "${BASE_URL}/nodeinfo?format=JSON"
```

## Step 1: Search Flows (Products) by Name

```bash
# Search for "Gipsfaserplatte" (no authentication)
curl -H "Accept: application/json" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100"

# With token-based authentication (if required)
curl -H "Accept: application/json" \
     -H "Authorization: Bearer ${TOKEN}" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100"

# With German language filter
curl -H "Accept: application/json" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON&lang=de&pageSize=100"
```

## Step 2: Get Vendor-Specific Products Only

```bash
# Get all vendor-specific products
curl -H "Accept: application/json" \
  "${BASE_URL}/flows/products/?type=specific&format=JSON&pageSize=100"

# Search vendor-specific products for Gipsfaserplatte
curl -H "Accept: application/json" \
  "${BASE_URL}/flows/products/?type=specific&format=JSON&pageSize=100" | \
  jq '.dataSetList.flow[] | select(.name."#text" | contains("Gipsfaser"))'
```

## Step 3: Search Processes (EPDs)

```bash
# Search for processes/EPDs related to Gipsfaserplatte
curl -H "Accept: application/json" \
  "${BASE_URL}/processes?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100"
```

## Step 4: Alternative Search Terms

```bash
# Try "Gipsfaser" (shorter term)
curl -H "Accept: application/json" \
  "${BASE_URL}/flows?search=true&name=Gipsfaser&format=JSON&pageSize=100"

# Try "gypsum fiber" (English)
curl -H "Accept: application/json" \
  "${BASE_URL}/flows?search=true&name=gypsum fiber&format=JSON&pageSize=100"
```

## Step 5: Get Detailed Flow Information (After you have a UUID)

Replace `{uuid}` with actual UUID from search results:

```bash
# Get full flow details (overview)
curl -H "Accept: application/json" \
  "${BASE_URL}/flows/{uuid}?format=JSON&view=overview"

# Get full flow details (complete)
curl -H "Accept: application/json" \
  "${BASE_URL}/flows/{uuid}?format=JSON&view=detail"

# Get flow metadata only
curl -H "Accept: application/json" \
  "${BASE_URL}/flows/{uuid}?format=JSON&view=metadata"
```

## Step 6: Get Manufacturer/Vendor Details (After you have vendor UUID)

Replace `{contact-uuid}` with vendor UUID from flow details:

```bash
curl -H "Accept: application/json" \
  "${BASE_URL}/contacts/{contact-uuid}?format=JSON"
```

## All-in-One Command Sequence

```bash
#!/bin/bash
BASE_URL="${1:-http://localhost:8091/Node}"
TOKEN="${2:-}"

# Set headers
HEADER_JSON="-H 'Accept: application/json'"
if [ -n "$TOKEN" ]; then
    HEADER_AUTH="-H 'Authorization: Bearer ${TOKEN}'"
else
    HEADER_AUTH=""
fi

echo "=== 1. Node Info ==="
eval curl -s ${HEADER_JSON} ${HEADER_AUTH} "\"${BASE_URL}/nodeinfo?format=JSON\""

echo -e "\n\n=== 2. Search Flows for Gipsfaserplatte ==="
eval curl -s ${HEADER_JSON} ${HEADER_AUTH} "\"${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100\""

echo -e "\n\n=== 3. Search Processes for Gipsfaserplatte ==="
eval curl -s ${HEADER_JSON} ${HEADER_AUTH} "\"${BASE_URL}/processes?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100\""

echo -e "\n\n=== 4. Get Vendor-Specific Products ==="
eval curl -s ${HEADER_JSON} ${HEADER_AUTH} "\"${BASE_URL}/flows/products/?type=specific&format=JSON&pageSize=100\""
```

## Pretty Print JSON (with jq)

Add `| jq '.'` to any command:

```bash
curl -H "Accept: application/json" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON" | jq '.'
```

## Count Only (Check if results exist)

```bash
curl -H "Accept: application/json" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON&countOnly=true"
```

## Common Base URL Patterns (From Documentation Examples)

These are **example URLs from the documentation**, not defaults that automatically work:

- `http://localhost:8091/Node` - Example for local development (port 8091)
- `http://localhost:8080/Node` - Another example (port 8080)
- `http://your-server.com/Node` - Production server example
- `http://your-server.com/DB` - Alternative path example
- `http://lci.acme.com/DB` - Example from docs
- `http://lcdn.thinkstep.com/Node` - Another example from docs

**Your actual endpoint depends on:**
1. Where soda4LCA is deployed (cloud, on-premises server, local machine)
2. How it was configured (port, path, domain)
3. Your organization's setup

**To find your actual endpoint:**
- Check with your IT/admin team
- Look at any existing integrations
- Try the `/nodeinfo` endpoint on known servers
- Check soda4LCA installation/configuration documentation

## Authentication

The API supports two authentication methods:

### Method 1: Token-Based (Recommended for cURL)

```bash
# Step 1: Get authentication token
# The response is plain text - the token itself
TOKEN=$(curl -s "${BASE_URL}/authenticate/getToken?userName=YOUR_USER&password=YOUR_PASS")

# Step 2: Use token in Authorization header for all requests
curl -H "Accept: application/json" \
     -H "Authorization: Bearer ${TOKEN}" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON"

# Complete example:
BASE_URL="http://localhost:8091/Node"
TOKEN=$(curl -s "${BASE_URL}/authenticate/getToken?userName=admin&password=secret")
curl -H "Accept: application/json" \
     -H "Authorization: Bearer ${TOKEN}" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON"
```

**Note:** The token response is plain text (not JSON). The token is returned directly as the response body on successful authentication (HTTP 200). On failure, you get HTTP 401 with "permission denied" or "user name and password must have a value".

### Method 2: Session-Based (Alternative)

```bash
# Step 1: Login (sets a session cookie)
curl -c cookies.txt -b cookies.txt \
  "${BASE_URL}/authenticate/login?userName=YOUR_USER&password=YOUR_PASS"

# Step 2: Use cookies for subsequent requests
curl -c cookies.txt -b cookies.txt \
     -H "Accept: application/json" \
  "${BASE_URL}/flows?search=true&name=Gipsfaserplatte&format=JSON"

# Step 3: Logout when done
curl -b cookies.txt "${BASE_URL}/authenticate/logout"
```

### Check Authentication Status

```bash
# Token-based: Just try a request with the token
curl -H "Authorization: Bearer ${TOKEN}" \
  "${BASE_URL}/authenticate/status"

# Session-based: Check status
curl -b cookies.txt "${BASE_URL}/authenticate/status"
```

### Authentication Errors

- **401 Unauthorized** + "permission denied" → Wrong credentials
- **401 Unauthorized** + "user name and password must have a value" → Missing parameters
- **403 Forbidden** → Token expired or API restricted to authenticated users only

