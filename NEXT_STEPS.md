# Next Steps: Working with Vendor-Specific Products

## What You Found

You discovered that Ökobau.dat contains **5,002 vendor-specific products** with detailed EPD data. These are real products from manufacturers with ecological impact data.

## Your Next Steps

### Step 1: Search for YOUR Specific Products

Don't browse through 5,002 products - instead, search for products that match your inventory:

```bash
# Activate virtual environment
source .venv/bin/activate

# Search for a specific product by name
python query_gipsfaserplatte.py --lang de

# Or search in English
python query_gipsfaserplatte.py --lang en
```

**Example searches:**
- Search for "Gipsfaserplatte" (gypsum board)
- Search for "Beton" (concrete)
- Search for "Dämmung" (insulation)

### Step 2: Extract Product Details

Once you find a product UUID, get its full details:

```python
from query_gipsfaserplatte import EPDApiClient

client = EPDApiClient("https://www.oekobaudat.de/OEKOBAU.DAT/resource")
product_uuid = "0093b8d5-46b7-46cc-b030-94197fe8bf48"  # Example UUID

# Get full product details
details = client.get_flow_details(product_uuid, format='json', view='detail')

# Get the EPD (process) associated with this product
# (You'll need to search processes separately)
```

### Step 3: Link Products to Your Inventory

Create a mapping between your products and Ökobau.dat UUIDs:

| Your Product ID | Your Product Name | Ökobau.dat UUID | Ökobau.dat Name | Status |
|-----------------|-------------------|-----------------|-----------------|--------|
| PROD-001 | Gypsum Board 12mm | 0093b8d5-... | OSB (Volumen) | ✅ Matched |
| PROD-002 | Concrete Block | 044e3eec-... | Beton C50/60 | ✅ Matched |

### Step 4: Get the Full EPD Data

Products (flows) link to EPDs (processes). To get environmental impact data:

1. **Search for EPDs by product name:**
   ```python
   client.search_processes_by_name("Your Product Name")
   ```

2. **Or find EPDs that use a specific flow:**
   - This requires the full API documentation
   - Check the process exchanges section

### Step 5: Extract Environmental Impact Data

Once you have an EPD UUID, you can extract:
- **Life cycle modules** (A1-A3, A4, B, C, D)
- **Environmental indicators** (GWP, AP, EP, etc.)
- **Resource use** (energy, water, materials)
- **Waste outputs**

## Practical Workflow

### Workflow 1: Quick Product Lookup

```bash
# 1. Search for your product
python query_gipsfaserplatte.py

# 2. Note the UUID from results
# 3. Get details
python -c "
from query_gipsfaserplatte import EPDApiClient
client = EPDApiClient('https://www.oekobaudat.de/OEKOBAU.DAT/resource')
details = client.get_flow_details('YOUR_UUID_HERE', format='json', view='detail')
import json
print(json.dumps(details, indent=2))
"
```

### Workflow 2: Batch Search Multiple Products

Create a CSV with your product names, then search:

```python
import csv
from query_gipsfaserplatte import EPDApiClient

client = EPDApiClient("https://www.oekobaudat.de/OEKOBAU.DAT/resource")

results = []

with open('your_products.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        product_name = row['ProductName']
        search_result = client.search_flows_by_name(product_name)
        # Process and store results
        results.append({
            'your_product': product_name,
            'search_results': search_result
        })
```

## What You Can Do With This Data

### Option A: Link to Existing Products (Recommended First Step)

1. ✅ Search database for each of your products
2. ✅ Create UUID mapping table
3. ✅ Store the mappings in your system
4. ✅ Query Ökobau.dat when you need environmental data

**Advantages:**
- Fast (minutes per product)
- No data collection needed
- Verified data from database

### Option B: Download EPD Data for Your System

1. Get EPD UUIDs for your products
2. Download full EPD XML files
3. Store locally in your database
4. Extract needed indicators

**Advantages:**
- Offline access
- Full control
- Can modify/extend data

### Option C: Use API Integration

1. Integrate API calls into your system
2. Query Ökobau.dat on-demand
3. Cache results locally
4. Update periodically

**Advantages:**
- Always current data
- No local storage needed
- Automatic updates

## Common Next Actions

### 1. Find Products You Actually Use

**Instead of:** Browsing all 5,002 products

**Do this:**
- List your top 20-50 products
- Search for each by name
- Build your custom mapping

### 2. Extract Environmental Impact Values

**What you need:**
- Product UUID (you have this)
- EPD Process UUID (search processes)
- Environmental indicator values (in EPD exchanges/LCIAResults)

### 3. Build Your Integration

**Choose your approach:**
- **Simple:** CSV mapping file
- **Medium:** Database table with UUIDs
- **Advanced:** API integration with caching

## Example: Finding a Complete EPD

```python
from query_gipsfaserplatte import EPDApiClient

base_url = "https://www.oekobaudat.de/OEKOBAU.DAT/resource"
client = EPDApiClient(base_url)

# 1. Find product
product_search = client.search_flows_by_name("Beton C50", format='json')
product_uuid = product_search['dataSetList']['flow'][0]['uuid']['#text']

# 2. Find EPD for this product
epd_search = client.search_processes_by_name("Beton", format='json')

# 3. Get EPD details (contains environmental impact data)
epd_uuid = epd_search['dataSetList']['process'][0]['uuid']['#text']
epd_details = client.get_flow_details(epd_uuid, format='json', view='detail')
```

## Tips

1. **Start with your highest-volume products** - these will have the biggest impact
2. **Use German product names** - the database is primarily German
3. **Try variations** - "Beton", "Beton C30", "Concrete", etc.
4. **Check manufacturer names** - some products are manufacturer-specific
5. **Use partial matches** - search for "Gips" instead of full "Gipsfaserplatte"

## Need Help?

- Check `GETTING_STARTED_GUIDE.md` for detailed workflows
- Review sample files in `sample_data/`
- Test with `extract_product_details.py` to explore products
- Use `query_gipsfaserplatte.py` as a template for custom searches

