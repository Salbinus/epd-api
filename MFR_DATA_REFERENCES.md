# MFR (Materials for Recycling) Data References in EPD Documentation

## Overview

**MFR** stands for **"Materials for Recycling"** (German: "Stoffe zum Recycling"). It is a special type of exchange flow in EPD datasets that represents materials that can be recycled at the end of a product's life cycle.

---

## 1. Flow Definition Reference

### Location: `EPD_reference_data/ILCD/flows/d7fe48a5-4103-49c8-9aae-b0b5dfdbd6ae.xml`

This is the **reference flow definition** for MFR:

- **UUID**: `d7fe48a5-4103-49c8-9aae-b0b5dfdbd6ae`
- **English Name**: "Materials for recycling (MFR)"
- **German Name**: "Stoffe zum Recycling (MFR)"
- **Spanish Name**: "Materiales para el reciclaje (MFR)"
- **Classification**: EPD EN 15804 > LCI Indikatoren
- **Type**: Other flow (General reminder flow)
- **Standard**: According to EN 15804

**Key Details:**
- This flow is used as a reference in EPD process datasets
- It's classified under "EPD EN 15804" category
- It's a standardized flow for tracking recyclable materials

---

## 2. Implementation in EPD Process Datasets

### Location: `sample_data/processes/57a4ae65-d305-421e-b21f-a3f0c35b8abe.xml` (Lines 312-333)

**Example MFR Exchange Structure:**

```xml
<exchange dataSetInternalID="48">
    <referenceToFlowDataSet type="flow data set" 
        refObjectId="d7fe48a5-4103-49c8-9aae-b0b5dfdbd6ae" 
        uri="../flows/d7fe48a5-4103-49c8-9aae-b0b5dfdbd6ae">
        <common:shortDescription xml:lang="en">Materials for recycling (MFR)</common:shortDescription>
    </referenceToFlowDataSet>
    <functionType>General reminder flow</functionType>
    <exchangeDirection>Output</exchangeDirection>
    <meanAmount>0.0</meanAmount>
    <common:other>
        <epd:amount epd:module="A1-A3">4.410651010381354</epd:amount>
        <epd:amount epd:module="D" epd:scenario="100% recycling">31.278374172480838</epd:amount>
        <epd:amount epd:module="A4" epd:scenario="Transport to Gdansk">14.735120106724057</epd:amount>
        <epd:amount epd:module="C4" epd:scenario="100% recycling">6.639792101665549</epd:amount>
        <epd:amount epd:module="C3" epd:scenario="100% recycling">31.15715945927831</epd:amount>
        <epd:amount epd:module="D" epd:scenario="100% incineration">29.10861491053785</epd:amount>
        <epd:amount epd:module="C3" epd:scenario="100% incineration">38.865450130529354</epd:amount>
        <epd:amount epd:module="A4" epd:scenario="Transport to Berlin">2.125899703404477</epd:amount>
        <epd:amount epd:module="C4" epd:scenario="100% incineration">32.862657638871134</epd:amount>
        <epd:referenceToUnitGroupDataSet refObjectId="ad38d542-3fe9-439d-9b95-2f5f7752acaf" 
            type="unit group data set" uri="../unitgroups/ad38d542-3fe9-439d-9b95-2f5f7752acaf">
            <common:shortDescription>kg</common:shortDescription>
        </epd:referenceToUnitGroupDataSet>
    </common:other>
</exchange>
```

**Key Characteristics:**
- **Exchange Direction**: Output (materials leaving the system for recycling)
- **Function Type**: General reminder flow
- **Module-Specific Amounts**: MFR data is broken down by life cycle modules (A1-A3, A4, C3, C4, D)
- **Scenario-Specific**: Amounts vary by end-of-life scenarios (recycling vs. incineration)
- **Unit**: Typically in kg (kilograms)

---

## 3. Code Implementation

### Location: `get_environmental_data.py` (Lines 263-283)

**Function: `extract_mfr_data()`**

```python
def extract_mfr_data(epd_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Extract Materials for Recycling (MFR) exchange data from EPD.
    
    Args:
        epd_data: Full EPD data dictionary
    
    Returns:
        Dictionary with MFR data including amounts by module, or None if not found
    """
    exchanges = extract_exchanges(epd_data)
    
    # Look for MFR exchange
    mfr_keywords = ['mfr', 'materials for recycling', 'stoffe zum recycling', 'recycling']
    
    for exchange in exchanges:
        flow_name = exchange.get('name', '').lower()
        if any(keyword in flow_name for keyword in mfr_keywords) and '(mfr)' in flow_name:
            return exchange
    
    return None
```

**Search Strategy:**
- Searches for exchanges containing keywords: 'mfr', 'materials for recycling', 'stoffe zum recycling', 'recycling'
- Requires "(mfr)" to be present in the flow name for positive identification
- Returns the first matching exchange with module-specific amounts

---

## 4. Display Function

### Location: `get_environmental_data.py` (Lines 336-349, 381-389)

**MFR Data Display:**

The script displays MFR data in two formats:

1. **Detailed Module Breakdown:**
   ```
   ♻️  Materials for recycling (MFR) [kg]
      A1-A3              :     4.4107 kg
      C3 (100% recycling):    31.1572 kg
      C4 (100% recycling):     6.6398 kg
      D (100% recycling) :    31.2784 kg
   ```

2. **Summary Format:**
   - Shows MFR data grouped by module and scenario
   - Includes unit information (typically kg)

---

## 5. Additional Sample Files

### Other EPD Files with MFR References:

1. **`sample_data/processes/Heizkoerper.xml`** (Line 319)
   - Contains MFR exchange with German description: "Stoffe zum Recycling (MFR)"

2. **`sample_data/processes/Kalk_(CaO__Feinkalk).xml`** (Line 303)
   - Contains MFR exchange with German description: "Stoffe zum Recycling (MFR)"

---

## 6. Schema Documentation

### Location: `doc/schemadoc/EPD_DataSet.html`

The schema documentation references recycling in the context of:
- Methodological advice on inclusion/exclusion of recycling
- General reminder flows (which MFR is classified as)

### Location: `doc/schemadoc/ILCD_Common_EnumerationValues.html`

References to recycling in enumeration values:
- "Substitution - recycling potential" (Line 823)
- Discussion of recycling burden and activities (Lines 815-828)
- Consequential modeling of recycling (Line 912)

---

## 7. Related Flows

### MER (Materials for Energy Recovery)

There is a related flow for energy recovery:
- **UUID**: `59a9181c-3aaf-46ee-8b13-2b3723b6e447`
- **English Name**: "Materials for energy recovery (MER)"
- **German Name**: "Stoffe für die Energierückgewinnung (MER)"
- **Location**: `EPD_reference_data/ILCD/flows/59a9181c-3aaf-46ee-8b13-2b3723b6e447.xml`

---

## 8. Life Cycle Modules Where MFR Appears

Based on the sample data, MFR amounts are typically reported for:

- **Module A1-A3**: Raw material supply, transport, manufacturing
- **Module A4**: Transport to construction site (scenario-dependent)
- **Module C3**: Waste processing (scenario-dependent: recycling vs. incineration)
- **Module C4**: Waste disposal (scenario-dependent: recycling vs. incineration)
- **Module D**: Benefits and loads beyond system boundary (scenario-dependent)

**Note**: MFR amounts vary significantly based on end-of-life scenarios (100% recycling vs. 100% incineration).

---

## 9. Usage in API Queries

### Extracting MFR Data via API:

1. **Get EPD Process Data:**
   ```bash
   GET /processes/{epd-uuid}?format=JSON&view=detail
   ```

2. **Search for MFR Exchange:**
   - Look in the `exchanges` section
   - Find exchange with `referenceToFlowDataSet.refObjectId = "d7fe48a5-4103-49c8-9aae-b0b5dfdbd6ae"`
   - Extract `epd:amount` elements with `epd:module` attributes

3. **Using Python Script:**
   ```bash
   python get_environmental_data.py "Product Name" --show-exchanges
   ```
   This will display MFR data if present in the EPD.

---

## 10. Key Takeaways

1. **MFR is a Standardized Flow**: Defined in reference data with UUID `d7fe48a5-4103-49c8-9aae-b0b5dfdbd6ae`

2. **Location in EPD**: Found in the `<exchanges>` section of process datasets

3. **Structure**: 
   - Output exchange (materials leaving system)
   - General reminder flow type
   - Module-specific amounts using `<epd:amount epd:module="...">`
   - Scenario-specific amounts using `epd:scenario` attribute

4. **Units**: Typically measured in kg (kilograms)

5. **EN 15804 Compliance**: MFR is part of the EN 15804 standard for EPDs

6. **End-of-Life Scenarios**: MFR amounts are scenario-dependent (recycling vs. incineration)

---

## 11. Documentation Files to Review

For more detailed information, refer to:

- **`doc/EPD Data Format – Technical Details.pdf`** - Technical specifications
- **`doc/EPD Data Format – Developer Quick Start Guide.pdf`** - Quick start guide
- **`doc/Developer_Documentation_Schemas.pdf`** - Schema documentation
- **`schemas/EPD_Extensions_2019.xsd`** - EPD extensions schema
- **`schemas/ILCD_ProcessDataSet.xsd`** - Process dataset schema

---

## 12. Example Query Workflow

To find MFR data for a product:

1. **Search for the product:**
   ```python
   results = client.search_processes_by_name("Wood panel")
   epd_uuid = results['dataSetList']['process'][0]['uuid']['#text']
   ```

2. **Get full EPD data:**
   ```python
   epd_data = client.get_process_details(epd_uuid, view='detail')
   ```

3. **Extract MFR data:**
   ```python
   mfr_data = extract_mfr_data(epd_data)
   if mfr_data:
       print(f"MFR amounts by module: {mfr_data.get('modules', {})}")
   ```

---

**Last Updated**: Based on EPD Data Format v1.2 and sample data analysis

