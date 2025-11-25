# Python 3.13 Compatibility Fix

## Issue
When running `bash scripts/setup_backend.sh` with Python 3.13, you may encounter a build error with `pydantic-core`:

```
TypeError: ForwardRef._evaluate() missing 1 required keyword-only argument: 'recursive_guard'
```

## Solution

The issue has been fixed by updating the dependencies in `backend/requirements.txt` to use newer versions that support Python 3.13:

**Updated versions:**
- `fastapi>=0.115.0` (was 0.104.1)
- `uvicorn[standard]>=0.32.0` (was 0.24.0)
- `pydantic>=2.10.0` (was 2.5.0)

## Installation Steps

1. **Clean install (if you already tried):**
   ```bash
   cd backend
   rm -rf .venv
   ```

2. **Run the setup script:**
   ```bash
   bash scripts/setup_backend.sh
   ```

   Or manually:
   ```bash
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip setuptools wheel
   CMAKE_ARGS="-DLLAMA_METAL=on" pip install llama-cpp-python --no-cache-dir
   pip install -r requirements.txt
   ```

3. **Verify installation:**
   ```bash
   source .venv/bin/activate
   python -c "import fastapi; import llama_cpp; import pydantic; print('✓ Success!')"
   ```

## What Was Fixed

1. **Updated requirements.txt** to use version ranges (`>=`) instead of pinned versions
2. **Upgraded pydantic** from 2.5.0 to 2.10.0+ (includes pydantic-core 2.41.5 with Python 3.13 support)
3. **Upgraded FastAPI** from 0.104.1 to 0.115.0+ for compatibility
4. **Updated setup script** to install setuptools and wheel before other packages

## Verified Working Versions

- Python: 3.13
- FastAPI: 0.121.3
- Pydantic: 2.12.4
- Pydantic-core: 2.41.5
- llama-cpp-python: 0.3.16

## Alternative: Use Python 3.11 or 3.12

If you prefer to avoid Python 3.13 compatibility issues altogether:

```bash
# Install Python 3.12 via Homebrew
brew install python@3.12

# Create venv with Python 3.12
python3.12 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Status

✅ **FIXED** - All dependencies now install successfully with Python 3.13
