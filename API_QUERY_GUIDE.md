# API Query Guide for "Gipsfaserplatte"

This guide shows you exactly how to query the EPD/LCA API for "Gipsfaserplatte" (gypsum fiber board).

## Prerequisites

1. **API Base URL** - You need the base URL of your EPD/LCA API endpoint. Common patterns:
   - `http://localhost:8091/Node` (local development)
   - `http://your-server.com/Node` (production)
   - `http://your-server.com/DB` (alternative path)
   - The API can auto-discover this via `/nodeinfo` endpoint!

2. **Authentication Token** (optional) - If the API requires authentication:
   ```bash
   # Get token first
   curl "http://your-api.com/authenticate/getToken?userName=your_user&password=your_pass"
   ```

## Discovering the Base URL

The API provides a `/nodeinfo` endpoint that returns the actual `baseURL`. You can use this to discover the correct endpoint:

```bash
# Get node info (returns baseURL)
curl "http://localhost:8091/Node/nodeinfo?format=JSON" | jq '.baseURL'

# Or with auto-discovery in Python script
python query_gipsfaserplatte.py --base-url http://localhost:8091/Node --auto-discover
```

## Quick Start

### Using Python Script

```bash
# Install required package
pip install requests

# Run with auto-discovery of base URL (recommended)
python query_gipsfaserplatte.py --base-url http://localhost:8091/Node --auto-discover

# Run with explicit base URL
python query_gipsfaserplatte.py --base-url http://your-api.com/Node --token YOUR_TOKEN

# Common base URL patterns from documentation:
# - http://localhost:8091/Node
# - http://your-server.com/Node  
# - http://your-server.com/DB
```

### Using cURL Commands

```bash
# Make script executable
chmod +x query_commands.sh

# Run with your API URL and optional token
./query_commands.sh https://your-api.com YOUR_TOKEN
```

### Manual cURL Examples

Replace `https://your-api.com` with your actual API base URL.

#### 1. Search Flows (Products) by Name

```bash
curl -H "Accept: application/json" \
  "https://your-api.com/flows?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100"
```

**With authentication:**
```bash
curl -H "Accept: application/json" \
     -H "Authorization: Bearer YOUR_TOKEN" \
  "https://your-api.com/flows?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100"
```

#### 2. Get Vendor-Specific Products Only

```bash
curl -H "Accept: application/json" \
  "https://your-api.com/flows/products/?type=specific&format=JSON&pageSize=100"
```

#### 3. Search Processes (EPDs)

```bash
curl -H "Accept: application/json" \
  "https://your-api.com/processes?search=true&name=Gipsfaserplatte&format=JSON&pageSize=100"
```

#### 4. Search with German Language Filter

```bash
curl -H "Accept: application/json" \
  "https://your-api.com/flows?search=true&name=Gipsfaserplatte&format=JSON&lang=de&pageSize=100"
```

#### 5. Get Detailed Flow Information (after you have a UUID)

```bash
# Replace {uuid} with actual UUID from search results
curl -H "Accept: application/json" \
  "https://your-api.com/flows/{uuid}?format=JSON&view=detail"
```

#### 6. Get Manufacturer/Vendor Details (after you have vendor UUID)

```bash
# Replace {contact-uuid} with vendor UUID from flow details
curl -H "Accept: application/json" \
  "https://your-api.com/contacts/{contact-uuid}?format=JSON"
```

## Expected Response Structure

### Flow Search Response (JSON)

```json
{
  "dataSetList": {
    "@totalSize": "5",
    "@startIndex": "0",
    "@pageSize": "100",
    "flow": [
      {
        "uuid": { "#text": "abc123-def456-..." },
        "name": { "#text": "Gipsfaserplatte XY, Manufacturer ABC", "@xml:lang": "de" },
        "dataSetVersion": { "#text": "01.00.000" },
        "vendorSpecificProduct": { "#text": "true" },
        "referenceToVendor": {
          "@refObjectId": "vendor-uuid-here",
          "@type": "contact data set"
        }
      }
    ]
  }
}
```

### What to Look For

1. **Vendor-Specific Products**: Check for `vendorSpecificProduct: true`
2. **Vendor UUID**: Found in `referenceToVendor.@refObjectId`
3. **Product Details**: Full details available via `GET /flows/{uuid}`
4. **Manufacturer Info**: Get via `GET /contacts/{vendor-uuid}`

## Alternative Search Terms

If "Gipsfaserplatte" returns no results, try:
- `Gipsfaser` (shorter German term)
- `gypsum fiber` (English)
- `gypsum fibre` (British English)
- `Gipsplatte` (generic gypsum board)
- Category-based search using `classId` if you know the category system

## Troubleshooting

### No Results Found

1. **Try different languages**: `&lang=en` or remove lang parameter
2. **Try partial matches**: Search for "Gipsfaser" instead of full term
3. **Check if generic products exist**: Remove `type=specific` filter
4. **Search by category**: Use `classId` parameter with category IDs

### Authentication Errors

1. **Get a new token**: `GET /authenticate/getToken?userName=...&password=...`
2. **Check token format**: Should be `Authorization: Bearer <token>`
3. **Token expired**: Generate a new one

### XML vs JSON

- Default format is often XML
- Add `&format=JSON` to get JSON responses
- XML responses can be parsed with tools like `xmllint` or Python's `xml.etree`

## Next Steps

Once you have results:

1. **Extract UUIDs** from search results
2. **Get full flow details** using the UUID
3. **Follow vendor references** to get manufacturer information
4. **Check for EPDs** (processes) related to the product
5. **Extract environmental data** from the full dataset

## Example Workflow

```bash
# 1. Search for product
SEARCH_RESULTS=$(curl -s "https://api.com/flows?search=true&name=Gipsfaserplatte&format=JSON")

# 2. Extract UUID (example - use jq or similar)
UUID=$(echo $SEARCH_RESULTS | jq -r '.dataSetList.flow[0].uuid."#text"')

# 3. Get full details
curl -s "https://api.com/flows/$UUID?format=JSON&view=detail" | jq '.'

# 4. Extract vendor UUID
VENDOR_UUID=$(echo $SEARCH_RESULTS | jq -r '.dataSetList.flow[0].referenceToVendor."@refObjectId"')

# 5. Get manufacturer details
curl -s "https://api.com/contacts/$VENDOR_UUID?format=JSON" | jq '.'
```

