# Understanding Flows vs Processes in Ökobau.dat

## Quick Summary

- **FLOWS** = **Products/Materials** (the "WHAT")
- **PROCESSES** = **EPDs/Environmental Data** (the "HOW" - life cycle assessment)

---

## FLOWS (Product Data)

### What They Are

**Flows** represent **products, materials, or substances** - the actual physical items in your inventory.

### Types of Flows

1. **Product Flow** (`typeOfDataSet: "Product flow"`)
   - Goods or services with positive economic value
   - Examples: "Concrete C50/60", "OSB Board", "Gypsum Board"
   - These are the products you buy/sell

2. **Elementary Flow**
   - Exchanges between nature (ecosphere) and technosphere
   - Examples: CO2 emissions, water consumption, raw materials from nature

3. **Waste Flow**
   - Materials with zero or negative economic value
   - Examples: waste to landfill, hazardous waste

### What Flows Contain

- **Product identification**: Name, UUID, classification
- **Physical properties**: Density, weight, dimensions (via MatML)
- **Vendor information**: Manufacturer, vendor-specific flags
- **Reference properties**: Units (kg, m², m³, pieces)
- **NO environmental impact data** ❌

### Example Flow Structure

```xml
<flowDataSet>
  <flowInformation>
    <dataSetInformation>
      <UUID>0093b8d5-46b7-46cc-b030-94197fe8bf48</UUID>
      <name>
        <baseName xml:lang="en">OSB (Volumen)</baseName>
      </name>
      <typeOfDataSet>Product flow</typeOfDataSet>
    </dataSetInformation>
  </flowInformation>
  <flowProperties>
    <!-- Physical properties like density, weight, etc. -->
  </flowProperties>
</flowDataSet>
```

### API Endpoints for Flows

- `GET /flows` - Search flows (products)
- `GET /flows/products` - Get product flows specifically
- `GET /flows/{uuid}` - Get specific flow details

---

## PROCESSES (EPD Data)

### What They Are

**Processes** represent **Environmental Product Declarations (EPDs)** - the complete life cycle assessment data for a product.

### Types of Processes

1. **EPD** (`typeOfDataSet: "EPD"`)
   - Full Environmental Product Declaration
   - Contains all environmental impact indicators
   - Most common type in Ökobau.dat

2. **LCI Result** (`typeOfDataSet: "LCI result"`)
   - Life Cycle Inventory result
   - Aggregated data for complete or partial life cycle

3. **Unit Process**
   - Single operation or process chain
   - Building blocks for larger assessments

### What Processes Contain

- **Environmental impact indicators** ✅
  - GWP (Global Warming Potential)
  - AP (Acidification Potential)
  - EP (Eutrophication Potential)
  - Primary Energy use
  - Resource consumption
  - Waste outputs

- **Life cycle modules** (A1-A3, A4, B, C, D)
- **Exchanges**: Inputs and outputs (references to flows)
- **Reference flow**: The product this EPD is for
- **LCIAResults**: Environmental indicator values by module

### Example Process Structure

```xml
<processDataSet>
  <processInformation>
    <dataSetInformation>
      <UUID>ee6d9736-2ddd-4d2d-acc1-3ea1031c1f9e</UUID>
      <name>
        <baseName xml:lang="en">1.3.11. Roof tiles (concrete)</baseName>
      </name>
      <typeOfDataSet>EPD</typeOfDataSet>
    </dataSetInformation>
    <quantitativeReference>
      <referenceToReferenceFlow>42</referenceToReferenceFlow>
    </quantitativeReference>
  </processInformation>
  <exchanges>
    <!-- Inputs and outputs (references to flows) -->
    <exchange>
      <referenceToFlowDataSet type="flow data set" refObjectId="...">
        <!-- Reference to a flow (product) -->
      </referenceToFlowDataSet>
    </exchange>
  </exchanges>
  <LCIAResults>
    <!-- Environmental impact data -->
    <LCIAResult>
      <referenceToLCIAMethodDataSet>
        <shortDescription>Climate change</shortDescription>
      </referenceToLCIAMethodDataSet>
      <other>
        <anies>
          <value>12.9765</value>
          <module>A1-A3</module>
        </anies>
      </other>
    </LCIAResult>
  </LCIAResults>
</processDataSet>
```

### API Endpoints for Processes

- `GET /processes` - Search processes (EPDs)
- `GET /processes/{uuid}` - Get specific EPD details
- `POST /processes` - Submit new EPD

---

## The Relationship

```
┌─────────────────┐
│   FLOW          │  ← Product definition
│   (Product)     │     "What is it?"
│                 │
│ - Name          │
│ - Properties    │
│ - Vendor info   │
│ - NO GWP ❌     │
└────────┬────────┘
         │
         │ referenced by
         │
         ▼
┌─────────────────┐
│   PROCESS       │  ← Environmental data
│   (EPD)         │     "What's the impact?"
│                 │
│ - References    │
│   Flow UUID     │
│ - GWP ✅        │
│ - AP, EP ✅     │
│ - Energy ✅     │
│ - Life cycle    │
│   modules       │
└─────────────────┘
```

### How They Connect

1. **A Process (EPD) references a Flow (Product)**
   - The EPD describes the environmental impact of a specific product
   - The reference flow in the process points to a flow UUID

2. **A Process contains Exchanges**
   - Exchanges reference other flows (inputs: materials, energy)
   - Exchanges reference other flows (outputs: products, waste)

3. **To get GWP for a product:**
   - Find the Flow (product) → Get its UUID
   - Find the Process (EPD) that references that Flow
   - Extract LCIAResults from the Process

---

## Practical Examples

### Example 1: Concrete Product

**FLOW (Product):**
- UUID: `044e3eec-7340-423a-8071-8c4bdb6395fb`
- Name: "Beton der Druckfestigkeitsklasse C 50/60"
- Type: Product flow
- Properties: Volume (m³), density, etc.
- **No GWP data here!**

**PROCESS (EPD):**
- UUID: `ee6d9736-2ddd-4d2d-acc1-3ea1031c1f9e`
- Name: "1.3.11. Roof tiles (concrete)"
- Type: EPD
- **Contains GWP: 12.98 kg CO2 eq. (A1-A3)**
- References the concrete flow as its reference flow

### Example 2: Finding Environmental Data

**Step 1: Find the Product (Flow)**
```bash
GET /flows?search=true&name=Beton
# Returns: Flow UUID = 044e3eec-7340-423a-8071-8c4bdb6395fb
```

**Step 2: Find the EPD (Process)**
```bash
GET /processes?search=true&name=Beton
# Returns: Process UUID = ee6d9736-2ddd-4d2d-acc1-3ea1031c1f9e
```

**Step 3: Get Environmental Data**
```bash
GET /processes/ee6d9736-2ddd-4d2d-acc1-3ea1031c1f9e?view=detail
# Returns: Full EPD with LCIAResults containing GWP, AP, EP, etc.
```

---

## Key Differences Table

| Aspect | FLOWS | PROCESSES |
|--------|-------|-----------|
| **What** | Products/Materials | Environmental Assessments (EPDs) |
| **Contains** | Product info, properties | Environmental impact data |
| **GWP Data** | ❌ No | ✅ Yes |
| **API Endpoint** | `/flows` | `/processes` |
| **XML Root** | `<flowDataSet>` | `<processDataSet>` |
| **Type Field** | `typeOfDataSet: "Product flow"` | `typeOfDataSet: "EPD"` |
| **Purpose** | Define WHAT the product is | Define WHAT the impact is |
| **Vendor-Specific** | Can be vendor-specific | Usually generic or average |

---

## When to Use Which

### Use FLOWS when you want to:
- ✅ Find product names and identifiers
- ✅ Get physical properties (density, weight, dimensions)
- ✅ Identify vendor-specific products
- ✅ Map your inventory to Ökobau.dat products
- ❌ **NOT for environmental impact data**

### Use PROCESSES when you want to:
- ✅ Get GWP, AP, EP, and other environmental indicators
- ✅ Get life cycle module data (A1-A3, B, C, D)
- ✅ Get resource consumption data
- ✅ Get waste output data
- ✅ **This is where all environmental data lives!**

---

## Common Workflow

1. **Search for your product** → Use `/flows` endpoint
   ```python
   flow_results = client.search_flows_by_name("Beton")
   product_uuid = flow_results['dataSetList']['flow'][0]['uuid']['#text']
   ```

2. **Find the EPD for that product** → Use `/processes` endpoint
   ```python
   process_results = client.search_processes_by_name("Beton")
   epd_uuid = process_results['dataSetList']['process'][0]['uuid']['#text']
   ```

3. **Extract environmental data** → Get process details
   ```python
   epd_data = client.get_flow_details(epd_uuid, view='detail')
   # Extract LCIAResults for GWP, AP, EP, etc.
   ```

---

## Summary

- **Flows = Products** (the physical items)
- **Processes = EPDs** (the environmental impact data)
- **To get GWP**: Always use Processes, not Flows
- **Flows describe WHAT**, Processes describe the IMPACT

**Remember**: When you need environmental data like GWP, you need to query **PROCESSES**, not flows!

