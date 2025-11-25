# Code Corrector 🔧

A local Python code correction application running on Mac M4 with DeepSeek Coder 1.3B model. Features a FastAPI backend, React frontend with Monaco Editor, and LoRA fine-tuning capabilities.

![Code Corrector](https://img.shields.io/badge/Python-3.10--3.13-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Mac%20M4-orange.svg)

## ✨ Features

- 🚀 **Local Inference**: Runs entirely on your Mac M4 using a quantized 1.3B model
- 🎨 **Modern UI**: React frontend with Monaco Editor for code editing
- ⚡ **Fast**: Metal-accelerated inference via llama-cpp-python
- 🔧 **Code Fixing**: Automatically fixes Python bugs and provides explanations
- 📊 **Unified Diff**: Shows exactly what changed in your code
- 🎯 **Fine-tuning**: LoRA fine-tuning on 4000 synthetic examples
- 💾 **Lightweight**: Q4_K_M quantization (~800MB model size)

## 🏗️ Architecture

```
CodeCorrector/
├── backend/              # FastAPI server
│   ├── main.py          # API endpoints
│   ├── model_loader.py  # Model management
│   └── requirements.txt
├── frontend/            # React + Vite app
│   ├── src/
│   │   ├── App.jsx     # Main component
│   │   ├── App.css     # Styling
│   │   └── index.css   # Global styles
│   └── package.json
├── scripts/             # Setup and utility scripts
│   ├── download_model.sh
│   ├── quantize_model.py
│   ├── setup_backend.sh
│   └── setup_frontend.sh
├── data/                # Datasets
│   ├── demo_examples.json
│   └── generate_synthetic_dataset.py
├── notebooks/           # Fine-tuning
│   └── finetune_lora.ipynb
└── models/             # Model files (gitignored)
```

## 📋 Prerequisites

- **macOS** with Apple Silicon (M1/M2/M3/M4)
- **Python 3.10 - 3.13** (3.13 fully supported!)
- **Node.js 18+**
- **16GB RAM** (recommended)
- **Homebrew** (for dependencies)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd CodeCorrector
```

### 2. Download the Model

Choose one of the following options:

**Option A: Download pre-quantized GGUF model (Recommended)**
```bash
bash scripts/download_model.sh
```

**Option B: Quantize from HuggingFace**
```bash
python scripts/quantize_model.py
```

### 3. Setup Backend

```bash
bash scripts/setup_backend.sh
```

This will:
- Create a virtual environment
- Install llama-cpp-python with Metal acceleration
- Install all dependencies

### 4. Setup Frontend

```bash
bash scripts/setup_frontend.sh
```

This will:
- Install Node.js dependencies
- Setup the React development environment

### 5. Run the Application

**Terminal 1 - Start Backend:**
```bash
cd backend
source .venv/bin/activate
python main.py
```

The backend will be available at `http://localhost:8000`

**Terminal 2 - Start Frontend:**
```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:5173`

### 6. Use the App

1. Open `http://localhost:5173` in your browser
2. Enter buggy Python code in the left pane
3. Click "Fix Code"
4. View the corrected code, explanation, and diff in the right pane

## 🎓 Fine-tuning with LoRA

### Generate Synthetic Dataset

```bash
cd data
python generate_synthetic_dataset.py
```

This creates 4000 synthetic examples of buggy→fixed Python code.

### Run Fine-tuning Notebook

```bash
cd notebooks
jupyter notebook finetune_lora.ipynb
```

The notebook covers:
- Dataset preparation
- Model loading with 8-bit quantization
- LoRA configuration (r=8, alpha=16)
- Training on M4 Mac
- Saving and merging adapters

**Training Time**: ~2-4 hours on M4 Mac

### Use Fine-tuned Model

After fine-tuning, convert the merged model to GGUF:

```bash
python scripts/quantize_model.py
```

The backend will automatically use the quantized model in `models/`.

## 📊 Dataset

### Demo Examples

10 curated Python bug fixes in `data/demo_examples.json`:
- Division by zero
- Index errors
- Key errors
- Type errors
- Logic errors
- And more...

### Synthetic Dataset

4000 generated examples covering:
- IndexError
- KeyError
- ZeroDivisionError
- TypeError
- AttributeError
- NameError
- ValueError
- Logic errors
- Off-by-one errors
- Mutable default arguments

## 🔧 API Reference

### POST /fix

Fix buggy Python code.

**Request:**
```json
{
  "code": "def add(a, b):\n  return a + b + c"
}
```

**Response:**
```json
{
  "fixed_code": "def add(a, b):\n  c = 0\n  return a + b + c",
  "explanation": "Defined variable 'c' before using it to prevent NameError.",
  "unified_diff": "--- buggy_code.py\n+++ fixed_code.py\n@@ -1,2 +1,3 @@\n def add(a, b):\n+  c = 0\n   return a + b + c"
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_path": "/path/to/model.gguf"
}
```

## ⚙️ Configuration

### Backend Configuration

Edit `backend/model_loader.py`:

```python
self.model = Llama(
    model_path=str(self.model_path),
    n_ctx=2048,        # Context window
    n_threads=8,       # CPU threads
    n_gpu_layers=-1,   # Use all GPU layers (Metal)
    verbose=False,
)
```

### Inference Parameters

Adjust in `backend/model_loader.py`:

```python
response = self.model(
    prompt,
    max_tokens=1024,      # Maximum response length
    temperature=0.2,      # Lower = more deterministic
    top_p=0.95,          # Nucleus sampling
    stop=["###", "\n\n\n"],  # Stop tokens
)
```

## 🐛 Troubleshooting

### Python 3.13 Compatibility

If you encounter pydantic-core build errors with Python 3.13, see [PYTHON_3.13_FIX.md](PYTHON_3.13_FIX.md) for the solution. The issue has been fixed in the latest requirements.txt.

### Model Not Found

```bash
# Download the model
bash scripts/download_model.sh

# Or quantize from HuggingFace
python scripts/quantize_model.py
```

### Backend Won't Start

```bash
# Reinstall llama-cpp-python with Metal support
cd backend
source .venv/bin/activate
CMAKE_ARGS="-DLLAMA_METAL=on" pip install llama-cpp-python --no-cache-dir --force-reinstall
```

### Frontend Connection Error

Make sure:
1. Backend is running on port 8000
2. Frontend is running on port 5173
3. CORS is properly configured in `backend/main.py`

### Out of Memory

Reduce batch size in fine-tuning:
```python
per_device_train_batch_size=2  # Instead of 4
gradient_accumulation_steps=8  # Instead of 4
```

### Slow Inference

Check Metal acceleration:
```python
# In Python REPL
from llama_cpp import Llama
model = Llama(model_path="models/deepseek-coder-1.3b-instruct.Q4_K_M.gguf", n_gpu_layers=-1)
# Should see "Using Metal" in output
```

## 📈 Performance

On Mac M4 with 16GB RAM:

| Metric | Value |
|--------|-------|
| Model Size | ~800MB (Q4_K_M) |
| Memory Usage | ~2-3GB |
| Inference Time | 2-5 seconds |
| Context Length | 2048 tokens |
| Training Time | 2-4 hours (4000 examples) |

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- [DeepSeek AI](https://github.com/deepseek-ai) for the base model
- [llama.cpp](https://github.com/ggerganov/llama.cpp) for GGUF inference
- [PEFT](https://github.com/huggingface/peft) for LoRA implementation
- [Monaco Editor](https://microsoft.github.io/monaco-editor/) for the code editor

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check the troubleshooting section
- Review the API documentation

---

**Built with ❤️ for Mac M4**
