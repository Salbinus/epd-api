# Setup Instructions

## Virtual Environment Setup

A Python virtual environment has been created for you. Here's how to use it:

### Activate the Virtual Environment

**On macOS/Linux:**
```bash
source .venv/bin/activate
```

**On Windows:**
```bash
.venv\Scripts\activate
```

### Install Dependencies

Once activated, install the required packages:

```bash
pip install -r requirements.txt
```

### Verify Installation

Test that everything works:

```bash
python query_gipsfaserplatte.py --help
```

### Deactivate

When you're done working:

```bash
deactivate
```

## Quick Start

1. **Activate the environment:**
   ```bash
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Test the API connection:**
   ```bash
   python query_gipsfaserplatte.py
   ```

The script is pre-configured to use the Ökobau.dat API base URL by default.

## Dependencies

- **requests**: For HTTP API calls to Ökobau.dat
- **lxml**: For XML parsing and validation (optional but recommended)

## Troubleshooting

If you get import errors, make sure:
- The virtual environment is activated (you should see `(.venv)` in your prompt)
- Dependencies are installed: `pip install -r requirements.txt`

