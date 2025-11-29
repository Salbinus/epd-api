# Ökobau.dat API Tools - README

Tools and scripts for querying and extracting environmental data from the Ökobau.dat database.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Available Scripts](#available-scripts)
- [Usage Examples](#usage-examples)
- [Platform-Specific Instructions](#platform-specific-instructions)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

- **Python 3.7+** (Python 3.8+ recommended)
- **pip** (Python package installer)
- **Internet connection** (to access Ökobau.dat API)

### Check Your Python Version

**Unix/macOS:**
```bash
python3 --version
# Should show: Python 3.7.x or higher
```

**Windows:**
```cmd
python --version
# Should show: Python 3.7.x or higher
```

If Python is not installed, download it from [python.org](https://www.python.org/downloads/)

---

## Installation

### Step 1: Clone or Download This Repository

Navigate to the project directory:
```bash
cd /path/to/EPD_Developer_Docs
```

### Step 2: Create Virtual Environment

**Unix/macOS (bash/zsh):**
```bash
python3 -m venv .venv
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
```

### Step 3: Activate Virtual Environment

**Unix/macOS:**
```bash
source .venv/bin/activate
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

> **Note for Windows PowerShell:** If you get an execution policy error, run:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

After activation, you should see `(.venv)` in your terminal prompt.

### Step 4: Install Dependencies

**All Platforms:**
```bash
pip install -r requirements.txt
```

This installs:
- `requests` - For API calls
- `lxml` - For XML parsing (optional but recommended)

### Step 5: Verify Installation

**All Platforms:**
```bash
python query_product.py --help
```

You should see the help message. If you get import errors, make sure the virtual environment is activated.

---

## Quick Start

### 1. Activate Virtual Environment

**Unix/macOS:**
```bash
source .venv/bin/activate
```

**Windows:**
```cmd
.venv\Scripts\activate.bat
```

### 2. Test API Connection

```bash
python query_product.py
```

This will search for "Gipsfaserplatte" and test the connection to Ökobau.dat.

### 3. Search for a Product

```bash
python search_your_products.py "Beton"
```

### 4. Get Environmental Data (GWP)

```bash
python get_environmental_data.py "Beton"
```

---

## Available Scripts

### 1. `query_product.py`

Basic API query tool - searches for products and EPDs.

**Usage:**
```bash
python query_product.py [options]
```

**Options:**
- `--base-url URL` - API base URL (default: Ökobau.dat)
- `--token TOKEN` - Authentication token (if needed)
- `--format {json,xml}` - Response format
- `--lang LANG` - Language code (de, en)
- `--auto-discover` - Auto-discover base URL

**Examples:**
```bash
# Search for a product
python query_product.py

# Search in English
python query_product.py --lang en

# Get JSON output
python query_product.py --format json
```

---

### 2. `search_your_products.py`

Search Ökobau.dat for your specific products.

**Usage:**
```bash
python search_your_products.py "Product Name"
python search_your_products.py "Product 1" "Product 2" "Product 3"
```

**Examples:**
```bash
# Search for single product
python search_your_products.py "Beton"

# Search for multiple products
python search_your_products.py "Beton" "Gipsfaserplatte" "OSB"

# Create search_products.txt file (one product per line) and run:
python search_your_products.py
```

---

### 3. `get_environmental_data.py`

Extract GWP and other environmental indicators from EPDs.

**Usage:**
```bash
python get_environmental_data.py "Product Name"
python get_environmental_data.py --epd-uuid UUID
python get_environmental_data.py --uuid PRODUCT_UUID "Product Name"
```

**Options:**
- `--epd-uuid UUID` - Direct EPD/Process UUID
- `--uuid UUID` - Product/Flow UUID (will search for associated EPD)
- `--format {json,table}` - Output format (default: table)
- `--show-exchanges` - Also show resource exchanges

**Examples:**
```bash
# Search by product name
python get_environmental_data.py "Beton"

# Use specific EPD UUID
python get_environmental_data.py --epd-uuid ff0f4b64-9735-4402-a053-dd34f2edd422

# Get JSON output
python get_environmental_data.py "Beton" --format json

# Show resource exchanges too
python get_environmental_data.py "Beton" --show-exchanges
```

---

### 4. `extract_product_details.py`

Extract detailed information about vendor-specific products.

**Usage:**
```bash
python extract_product_details.py
```

This script:
- Lists all vendor-specific products
- Shows product summaries
- Displays detailed product information
- Shows vendor/manufacturer details

---

## Usage Examples

### Example 1: Find GWP for Concrete

**Unix/macOS/Windows:**
```bash
# Activate virtual environment first
source .venv/bin/activate  # Unix/macOS
# OR
.venv\Scripts\activate.bat  # Windows

# Get GWP data
python get_environmental_data.py "Beton"
```

**Output:**
```
📊 Global Warming Potential - total (GWP-total) [kg CO2 eq.]
   A1-A3: 12.9765 kg CO2 eq.
   B1: -3.1713 kg CO2 eq.
   ...
```

### Example 2: Search for Multiple Products

**Unix/macOS/Windows:**
```bash
python search_your_products.py "Beton" "Gipsfaserplatte" "OSB"
```

### Example 3: Get JSON Output for Integration

**Unix/macOS/Windows:**
```bash
python get_environmental_data.py "Beton" --format json > beton_gwp.json
```

### Example 4: Use Specific UUID

**Unix/macOS/Windows:**
```bash
python get_environmental_data.py --epd-uuid ff0f4b64-9735-4402-a053-dd34f2edd422
```

---

## Platform-Specific Instructions

### Unix/macOS (Linux, macOS)

**Activate Virtual Environment:**
```bash
source .venv/bin/activate
```

**Run Scripts:**
```bash
python3 query_product.py
# OR (if python3 is aliased to python)
python query_product.py
```

**Make Scripts Executable (Optional):**
```bash
chmod +x query_product.py
chmod +x search_your_products.py
chmod +x get_environmental_data.py
```

Then you can run directly:
```bash
./query_product.py
```

**Deactivate Virtual Environment:**
```bash
deactivate
```

---

### Windows

#### Command Prompt (cmd.exe)

**Activate Virtual Environment:**
```cmd
.venv\Scripts\activate.bat
```

**Run Scripts:**
```cmd
python query_product.py
```

**Deactivate:**
```cmd
deactivate
```

#### PowerShell

**Activate Virtual Environment:**
```powershell
.venv\Scripts\Activate.ps1
```

**If you get execution policy error:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Run Scripts:**
```powershell
python query_product.py
```

**Deactivate:**
```powershell
deactivate
```

#### Windows Subsystem for Linux (WSL)

If using WSL, follow the **Unix/macOS** instructions above.

---

## Common Workflows

### Workflow 1: Find GWP for Your Products

```bash
# 1. Activate environment
source .venv/bin/activate  # Unix/macOS
# OR
.venv\Scripts\activate.bat  # Windows

# 2. Search for your product
python search_your_products.py "Your Product Name"

# 3. Get GWP data
python get_environmental_data.py "Your Product Name"
```

### Workflow 2: Batch Process Multiple Products

**Create a file `my_products.txt`:**
```
Beton
Gipsfaserplatte
OSB
Steel
```

**Unix/macOS:**
```bash
while read product; do
    python get_environmental_data.py "$product" --format json >> results.json
done < my_products.txt
```

**Windows (PowerShell):**
```powershell
Get-Content my_products.txt | ForEach-Object {
    python get_environmental_data.py $_ --format json >> results.json
}
```

### Workflow 3: Extract GWP to CSV

**Unix/macOS:**
```bash
python get_environmental_data.py "Beton" --format json | \
    python -c "import sys, json; data=json.load(sys.stdin); \
    print('Product,GWP_A1A3,Unit'); \
    gwp=[i for i in data['indicators'] if 'Global Warming Potential - total' in i['name']][0]; \
    print(f'Beton,{gwp[\"modules\"][\"A1-A3\"]},{gwp[\"unit\"]}')" > gwp_data.csv
```

---

## Troubleshooting

### Problem: "python: command not found"

**Solution:**
- **Unix/macOS:** Use `python3` instead of `python`
- **Windows:** Make sure Python is installed and added to PATH

**Check installation:**
```bash
python3 --version  # Unix/macOS
python --version   # Windows
```

### Problem: "ModuleNotFoundError: No module named 'requests'"

**Solution:**
1. Make sure virtual environment is activated (you should see `(.venv)` in prompt)
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Problem: "Permission denied" (Unix/macOS)

**Solution:**
Make scripts executable:
```bash
chmod +x *.py
```

### Problem: PowerShell execution policy error (Windows)

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problem: "404 Client Error" when querying API

**Solution:**
- Check if the UUID is correct
- Verify you're using the correct endpoint:
  - Flows (products): `/flows/{uuid}`
  - Processes (EPDs): `/processes/{uuid}`
- Try searching by name first to get the correct UUID

### Problem: "No results found"

**Solution:**
- Try different search terms (German vs English)
- Use partial matches ("Beton" instead of "Beton C50/60")
- Check spelling
- Try searching in different language: `--lang de` or `--lang en`

### Problem: Virtual environment not activating

**Unix/macOS:**
```bash
# Make sure you're in the project directory
cd /path/to/EPD_Developer_Docs

# Recreate virtual environment if needed
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
```

**Windows:**
```cmd
# Make sure you're in the project directory
cd C:\path\to\EPD_Developer_Docs

# Recreate virtual environment if needed
rmdir /s .venv
python -m venv .venv
.venv\Scripts\activate.bat
```

---

## API Base URL

The default API base URL is:
```
https://www.oekobaudat.de/OEKOBAU.DAT/resource
```

This is pre-configured in all scripts. You can override it with `--base-url` if needed.

---

## Getting Help

### Script Help

All scripts have built-in help:
```bash
python query_product.py --help
python get_environmental_data.py --help
python search_your_products.py --help
```

### Documentation Files

- `GETTING_STARTED_GUIDE.md` - Comprehensive getting started guide
- `FLOWS_VS_PROCESSES.md` - Understanding flows vs processes
- `NEXT_STEPS.md` - What to do after initial setup
- `API_QUERY_GUIDE.md` - API usage examples

---

## File Structure

```
EPD_Developer_Docs/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── .venv/                       # Virtual environment (created)
├── query_product.py     # Basic API query tool
├── search_your_products.py      # Product search tool
├── get_environmental_data.py    # GWP extraction tool
├── extract_product_details.py   # Product details extractor
├── GETTING_STARTED_GUIDE.md     # Getting started guide
├── FLOWS_VS_PROCESSES.md        # Flows vs processes explanation
├── NEXT_STEPS.md                # Next steps guide
├── API_QUERY_GUIDE.md           # API query examples
└── doc/                         # Documentation files
```

---

## Quick Reference

### Activate Environment

**Unix/macOS:**
```bash
source .venv/bin/activate
```

**Windows:**
```cmd
.venv\Scripts\activate.bat
```

### Search for Product
```bash
python search_your_products.py "Product Name"
```

### Get GWP Data
```bash
python get_environmental_data.py "Product Name"
```

### Get GWP for Specific UUID
```bash
python get_environmental_data.py --epd-uuid UUID_HERE
```

### Get JSON Output
```bash
python get_environmental_data.py "Product Name" --format json
```

### Deactivate Environment
```bash
deactivate
```

---

## License

See project documentation for license information.

---

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the documentation files
3. Check script help: `python script_name.py --help`

---

**Last Updated:** Based on Ökobau.dat API and EPD Data Format v1.2

