# Getting Started: Adding Ecological Data to Your Products

## Quick Reference: API Base URL

**Ökobau.dat API Base URL:** `https://www.oekobaudat.de/OEKOBAU.DAT/resource`

**Quick Test:**
```bash
curl "https://www.oekobaudat.de/OEKOBAU.DAT/resource/nodeinfo?format=JSON"
```

---

## Executive Summary

This guide provides a strategic approach to adding Environmental Product Declaration (EPD) data to your products in the Ökobau.dat database. Based on industry best practices, this is a step-by-step roadmap that scales from pilot projects to full implementation.

---

## Phase 1: Assessment & Planning (Week 1-2)

### 1.1 Understand Your Starting Point

**Inventory your products:**
- List all products in your stock
- Identify which products already have EPD data (from manufacturers, EPD databases, etc.)
- Categorize products by:
  - **High priority**: Products frequently used, high volume, or customer-requested
  - **Medium priority**: Standard products with moderate usage
  - **Low priority**: Specialty or low-volume items

**Data availability assessment:**
- Do you have existing LCA studies for any products?
- Are there industry-average EPDs available for product categories?
- Do manufacturers provide EPD data (check their websites, product sheets)?

### 1.2 Define Your Goals

**Choose your approach:**

1. **Data Consumer** (Start here if you're just reselling products):
   - Use existing EPD data from manufacturers/databases
   - Query the database for existing EPDs
   - Link your products to existing flows/processes

2. **Data Provider** (If you manufacture or heavily modify products):
   - Create new EPD datasets for your products
   - Requires LCA expertise and data collection
   - May need third-party verification

3. **Hybrid Approach** (Recommended for most):
   - Use existing data where available
   - Create new EPDs only for unique/modified products
   - Gradually build up your own EPD portfolio

---

## Phase 2: Technical Setup (Week 2-3)

### 2.1 Connect to the Database

**Get API access:**
```bash
# Test connection using the provided script
python query_gipsfaserplatte.py --base-url https://www.oekobaudat.de/OEKOBAU.DAT/resource --auto-discover

# Or use cURL for manual testing
curl "https://www.oekobaudat.de/OEKOBAU.DAT/resource/nodeinfo?format=JSON"
```

**Key endpoints you'll use:**
- `/flows` - Search and retrieve product data
- `/processes` - Search and retrieve EPD data
- `/contacts` - Manufacturer/vendor information
- `/processes` (POST) - Submit new EPD datasets

### 2.2 Required Tools

**Essential:**
- Python 3.x with `requests` library (for API interaction)
- Text editor or XML editor (for EPD file creation)
- Validation tools (see `validation-profiles/` directory)

**Optional but recommended:**
- XML schema validator
- LCA software (GaBi, SimaPro, openLCA) if creating new EPDs

---

## Phase 3: Data Collection Strategy (Week 3-4)

### 3.1 For Existing Products (Recommended First Step)

**Search for existing EPD data:**

1. **Use the API to find products:**
   ```python
   # Search for your product by name
   client.search_flows_by_name("Your Product Name", format='json')
   
   # Check for EPDs (processes)
   client.search_processes_by_name("Your Product Name", format='json')
   ```

2. **Check manufacturer websites:**
   - Many manufacturers publish EPDs on their websites
   - Download EPD PDFs or XML files
   - Look for Ökobau.dat compatible formats

3. **Query industry databases:**
   - eco.platform
   - EPD International
   - IBU (Institut Bauen und Umwelt e.V.)
   - Manufacturers' EPD portals

### 3.2 Data Mapping Strategy

**Create a mapping table:**

| Your Product ID | Product Name | Manufacturer | Existing EPD UUID | EPD Source | Status |
|----------------|--------------|--------------|-------------------|------------|--------|
| PROD-001 | Gypsum Board 12mm | Company X | 57a4ae65-d305-... | Database | ✓ Linked |
| PROD-002 | Concrete Block | Company Y | - | - | ⚠ Needs EPD |
| PROD-003 | Insulation | Company Z | - | - | ⚠ Needs EPD |

---

## Phase 4: Implementation Approaches

### 4.1 Approach A: Use Existing EPD Data (Fastest - 1-2 weeks)

**Best for:** Products already in the database or with published EPDs

**Steps:**
1. Search database for your products
2. Extract UUIDs of matching EPDs
3. Create a lookup table: `YourProductID → EPD_UUID`
4. Use the UUIDs in your applications/queries

**Example:**
```python
# Find EPD for your product
results = client.search_flows_by_name("Gipsfaserplatte", format='json')
epd_uuid = results['dataSetList']['flow'][0]['uuid']['#text']

# Get full EPD details
epd_details = client.get_flow_details(epd_uuid, format='json')
```

### 4.2 Approach B: Create New Flow References (Intermediate - 2-4 weeks)

**Best for:** Products that match generic categories but need vendor-specific tracking

**Steps:**
1. Find generic flow (e.g., "Wood panel - generic")
2. Create a vendor-specific flow referencing the generic
3. Link to your manufacturer contact
4. Submit via API

**Example Flow XML structure:**
```xml
<flowDataSet>
  <flowInformation>
    <dataSetInformation>
      <common:UUID>YOUR-NEW-UUID</common:UUID>
      <name>
        <baseName xml:lang="en">Your Product Name</baseName>
      </name>
    </dataSetInformation>
  </flowInformation>
  <modellingAndValidation>
    <LCIMethod>
      <common:other>
        <!-- Mark as vendor-specific -->
        <epd:vendorSpecificProduct>true</epd:vendorSpecificProduct>
        <epd:referenceToVendor type="contact data set" 
            refObjectId="YOUR-VENDOR-UUID">
          <common:shortDescription>Your Company</common:shortDescription>
        </epd:referenceToVendor>
        <!-- Link to generic product -->
        <epd:isA type="flow data set" 
            refObjectId="GENERIC-FLOW-UUID">
          <common:shortDescription>Generic reference</common:shortDescription>
        </epd:isA>
      </common:other>
    </LCIMethod>
  </modellingAndValidation>
</flowDataSet>
```

### 4.3 Approach C: Create Full EPD Datasets (Advanced - 4-12 weeks)

**Best for:** Custom manufactured products or heavily modified products

**Requirements:**
- LCA study completion (following EN 15804)
- Environmental impact data for all life cycle phases
- Third-party verification (often required)
- PCR (Product Category Rules) compliance

**Key data you need:**
- **Module A1-A3**: Raw material supply, transport, manufacturing
- **Module A4**: Transport to construction site
- **Module B**: Use stage (if applicable)
- **Module C**: End-of-life scenarios
- **Module D**: Benefits and loads beyond system boundary

**Refer to sample files:**
- `sample_data/processes/sample_EPD.xml` - Template structure
- `sample_data/processes/57a4ae65-d305-421e-b21f-a3f0c35b8abe.xml` - Complete example

---

## Phase 5: Data Submission

### 5.1 Prepare Your Dataset

**Before submission:**
1. Validate XML against schemas in `schemas/` directory
2. Ensure all required UUIDs are valid (or create new ones)
3. Verify references to contacts, flows, unit groups, etc.
4. Test with validation profiles (`validation-profiles/`)

### 5.2 Submit via API

**Single dataset:**
```bash
curl -X POST "https://www.oekobaudat.de/OEKOBAU.DAT/resource/processes" \
  -H "Content-Type: application/xml" \
  -H "stock: YOUR_DATASTOCK_UUID" \
  --data-binary @your_epd.xml
```

**Multiple datasets (ZIP):**
```bash
curl -X POST "https://www.oekobaudat.de/OEKOBAU.DAT/resource/processes" \
  -F "file=@datasets.zip" \
  -F "zipFileName=datasets.zip" \
  -F "stock=YOUR_DATASTOCK_UUID"
```

**Using Python:**
```python
import requests

api_base_url = "https://www.oekobaudat.de/OEKOBAU.DAT/resource"

with open('your_epd.xml', 'rb') as f:
    headers = {
        'Content-Type': 'application/xml',
        'stock': 'YOUR_DATASTOCK_UUID'
    }
    # Add authentication if needed
    # headers['Authorization'] = f'Bearer {token}'
    
    response = requests.post(
        f"{api_base_url}/processes",
        headers=headers,
        data=f
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
```

### 5.3 Verify Submission

```python
# Check if your EPD was added
search_results = client.search_processes_by_name("Your Product Name")
# Verify your UUID appears in results
```

---

## Phase 6: Practical Workflow for Your Inventory

### 6.1 Daily Workflow (Once Set Up)

**For each new product:**

1. **Check database first** (30 seconds):
   ```python
   results = search_flows_by_name(product_name)
   if results: # Found existing EPD
       link_product_to_epd(product_id, epd_uuid)
   ```

2. **Check manufacturer website** (2 minutes):
   - Search manufacturer + "EPD" + product name
   - Download if available
   - Extract UUID or import XML

3. **If no EPD found:**
   - Add to "Needs EPD" queue
   - Prioritize by product volume/importance
   - Schedule EPD creation for high-priority items

### 6.2 Batch Processing

**For bulk updates:**

1. Export your product list (CSV/Excel)
2. Use Python script to:
   - Search API for each product
   - Match products to EPDs
   - Generate mapping file
3. Import mapping into your system
4. Handle unmatched products separately

---

## Phase 7: Quality Assurance

### 7.1 Validation Checklist

Before using EPD data:
- [ ] Dataset validates against schema
- [ ] All UUID references are valid
- [ ] Dates are current (not expired)
- [ ] Geographic scope matches your use case
- [ ] Units and flow properties are correct
- [ ] Life cycle phases (modules) are complete
- [ ] Compliance declarations present (EN 15804, etc.)

### 7.2 Common Issues & Solutions

**Issue:** "No matching EPD found"
- Try alternative product names
- Search by material/category instead
- Check if generic dataset exists
- Contact manufacturer for EPD

**Issue:** "EPD expired or outdated"
- Check `dataSetValidUntil` date
- Look for newer version
- Consider using with disclaimer

**Issue:** "Wrong geographic scope"
- EPDs are region-specific
- Check `locationOfOperationSupplyOrProduction`
- Find location-appropriate EPD or create new one

**Issue:** "Missing life cycle phases"
- Some EPDs only include A1-A3 (cradle to gate)
- Check `exchanges` section for modules
- May need to supplement with transport/use/EoL data

---

## Phase 8: Integration with Your Systems

**Base URL:** `https://www.oekobaudat.de/OEKOBAU.DAT/resource`

All API endpoints are relative to this base URL:
- Flows: `https://www.oekobaudat.de/OEKOBAU.DAT/resource/flows`
- Processes (EPDs): `https://www.oekobaudat.de/OEKOBAU.DAT/resource/processes`
- Contacts: `https://www.oekobaudat.de/OEKOBAU.DAT/resource/contacts`

### 8.1 Database Integration

**Create mapping table:**
```sql
CREATE TABLE product_epd_mapping (
    product_id VARCHAR(50) PRIMARY KEY,
    epd_uuid VARCHAR(36),
    epd_version VARCHAR(20),
    valid_until DATE,
    last_updated TIMESTAMP,
    FOREIGN KEY (epd_uuid) REFERENCES epds(uuid)
);
```

### 8.2 API Integration Pattern

```python
from query_gipsfaserplatte import EPDApiClient

class ProductEPDManager:
    def __init__(self, base_url="https://www.oekobaudat.de/OEKOBAU.DAT/resource"):
        self.api = EPDApiClient(base_url)
        self.cache = {}  # Cache EPD lookups
    
    def get_epd_for_product(self, product_name):
        # Check cache first
        if product_name in self.cache:
            return self.cache[product_name]
        
        # Search database
        results = self.api.search_flows_by_name(product_name)
        if results and 'flow' in results.get('dataSetList', {}):
            epd_uuid = results['dataSetList']['flow'][0]['uuid']['#text']
            epd_data = self.api.get_flow_details(epd_uuid)
            self.cache[product_name] = epd_data
            return epd_data
        
        return None
    
    def batch_lookup(self, product_list):
        """Process multiple products"""
        results = {}
        for product in product_list:
            epd = self.get_epd_for_product(product)
            results[product] = epd
        return results
```

---

## Phase 9: Maintenance & Updates

### 9.1 Regular Updates

**Schedule:**
- **Weekly**: Check for new EPDs in your product categories
- **Monthly**: Review EPD expiration dates
- **Quarterly**: Update high-priority products
- **Annually**: Comprehensive audit of all product EPDs

### 9.2 Monitoring

**Track:**
- Products with expired EPDs
- Products without EPDs (prioritize by volume)
- New EPDs available for your products
- Database schema/format changes

---

## Recommended Starting Sequence

### Week 1: Foundation
1. ✅ Set up API connection
2. ✅ Test queries on 5-10 sample products
3. ✅ Create product inventory spreadsheet

### Week 2: Initial Data Collection
1. ✅ Search database for top 20 products
2. ✅ Document which have EPDs
3. ✅ Create product → EPD mapping

### Week 3-4: Integration
1. ✅ Set up automated lookup system
2. ✅ Integrate with your product database
3. ✅ Handle missing EPD cases

### Month 2+: Expansion
1. ✅ Expand to all products
2. ✅ Identify products needing new EPDs
3. ✅ Plan EPD creation for high-priority items

---

## Quick Reference: Key Files & Resources

**Documentation:**
- `API_QUERY_GUIDE.md` - API usage examples
- `doc/EPD Data Format – Developer Quick Start Guide.pdf` - Format basics
- `doc/EPD Data Format – Technical Details.pdf` - Detailed specifications

**Sample Data:**
- `sample_data/processes/sample_EPD.xml` - EPD template
- `sample_data/processes/57a4ae65-d305-421e-b21f-a3f0c35b8abe.xml` - Complete EPD example
- `sample_data/flows/referenceflow.xml` - Flow (product) example

**Schemas:**
- `schemas/EPD_DataSet.xsd` - Main EPD schema
- `schemas/EPD_Extensions_2019.xsd` - Extensions schema

**Tools:**
- `query_gipsfaserplatte.py` - API query script (adapt for your needs)
- `validation-profiles/` - Validation JAR files

---

## Getting Help

**Resources:**
1. Check API documentation in `doc/Service_API/`
2. Review sample XML files for structure
3. Validate against schemas before submission
4. Test with small datasets first

**Common Questions:**
- **Q: Do I need LCA expertise?**
  - A: Only if creating new EPDs. Using existing data requires minimal expertise.

- **Q: How much does this cost?**
  - A: Using existing data is typically free. Creating new EPDs may require LCA software, consultants, or verification services.

- **Q: How long does it take?**
  - A: Linking to existing EPDs: minutes per product. Creating new EPDs: weeks to months depending on complexity.

- **Q: What if my product doesn't have an EPD?**
  - A: Use generic/industry-average EPDs for the product category, or create a new one.

---

## Next Steps

1. **Start small**: Pick 5-10 products and practice the workflow
2. **Build automation**: Create scripts to streamline repetitive tasks
3. **Scale gradually**: Expand to more products as you gain experience
4. **Consider partnerships**: Work with LCA consultants for new EPD creation
5. **Stay current**: Monitor for database updates and new EPDs

**Remember**: You don't need to do everything at once. Start with existing data, build your skills, and gradually expand to creating new EPDs for your unique products.

---

*Last updated: Based on EPD Data Format v1.2 and Service API documentation*

