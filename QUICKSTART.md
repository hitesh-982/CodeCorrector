# Code Corrector - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Download the Model (5-10 minutes)

The easiest way is to download a pre-quantized GGUF model:

```bash
cd CodeCorrector
bash scripts/download_model.sh
```

**Note**: If the automatic download doesn't work, you can:
1. Visit https://huggingface.co/TheBloke/deepseek-coder-1.3b-instruct-GGUF
2. Download `deepseek-coder-1.3b-instruct.Q4_K_M.gguf`
3. Place it in the `models/` directory

### Step 2: Setup Backend (2-3 minutes)

```bash
bash scripts/setup_backend.sh
```

This installs:
- Python virtual environment
- llama-cpp-python with Metal acceleration
- FastAPI and dependencies

### Step 3: Setup Frontend (1-2 minutes)

```bash
bash scripts/setup_frontend.sh
```

This installs:
- React and Vite
- Monaco Editor
- Axios for API calls

### Step 4: Start the Application

**Terminal 1 - Backend:**
```bash
cd backend
source .venv/bin/activate
python main.py
```

Wait for: `Model loaded successfully with Metal acceleration!`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### Step 5: Use the App

1. Open http://localhost:5173
2. Enter buggy Python code (or click "Load Example")
3. Click "Fix Code"
4. View the corrected code, explanation, and diff!

## 🎯 Example Usage

Try this buggy code:

```python
def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)

result = calculate_average([])
print(result)
```

The app will:
1. Identify the bug (division by zero)
2. Provide fixed code with a check for empty list
3. Explain what was wrong
4. Show a unified diff

## 🔧 Troubleshooting

### "Model file not found"
Run `bash scripts/download_model.sh` or manually download the model.

### "Cannot connect to backend"
Make sure the backend is running on port 8000. Check Terminal 1 for errors.

### "llama-cpp-python installation failed"
Try manual installation:
```bash
cd backend
source .venv/bin/activate
CMAKE_ARGS="-DLLAMA_METAL=on" pip install llama-cpp-python --no-cache-dir
```

## 📚 Next Steps

- **Fine-tune the model**: See `notebooks/finetune_lora.ipynb`
- **Generate more data**: Run `python data/generate_synthetic_dataset.py`
- **Customize prompts**: Edit `backend/model_loader.py`
- **Adjust UI**: Modify `frontend/src/App.jsx` and `frontend/src/App.css`

## 💡 Tips

- The first inference may take 10-15 seconds as the model loads
- Subsequent inferences are much faster (2-5 seconds)
- Use the "Load Example" button to test different bug types
- Check the "Diff" tab to see exactly what changed

---

**Need help?** Check the main [README.md](README.md) for detailed documentation.
