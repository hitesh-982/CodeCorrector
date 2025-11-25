"""
Quantize DeepSeek Coder 1.3B model to GGUF Q4_K_M format.

This script downloads the original HuggingFace model and converts it to GGUF format
using llama.cpp for optimal performance on Mac M4.
"""

import os
import sys
import subprocess
from pathlib import Path
import shutil

def check_requirements():
    """Check if required tools are available."""
    print("🔍 Checking requirements...")
    
    # Check Python packages
    try:
        import torch
        print("  ✓ PyTorch installed")
    except ImportError:
        print("  ❌ PyTorch not found. Install with: pip install torch")
        return False
    
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        print("  ✓ Transformers installed")
    except ImportError:
        print("  ❌ Transformers not found. Install with: pip install transformers")
        return False
    
    return True

def download_hf_model(model_name, output_dir):
    """Download model from HuggingFace."""
    print(f"\n📥 Downloading {model_name} from HuggingFace...")
    
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        
        # Download tokenizer
        print("  Downloading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        tokenizer.save_pretrained(output_dir)
        
        # Download model
        print("  Downloading model (this may take a while)...")
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype="auto",
            device_map="cpu"
        )
        model.save_pretrained(output_dir)
        
        print(f"  ✓ Model saved to {output_dir}")
        return True
        
    except Exception as e:
        print(f"  ❌ Error downloading model: {e}")
        return False

def convert_to_gguf(model_dir, output_file):
    """Convert HuggingFace model to GGUF format."""
    print("\n🔄 Converting to GGUF format...")
    
    # Check if llama.cpp is available
    llama_cpp_dir = Path.home() / "llama.cpp"
    
    if not llama_cpp_dir.exists():
        print("\n📦 llama.cpp not found. Cloning repository...")
        try:
            subprocess.run([
                "git", "clone", 
                "https://github.com/ggerganov/llama.cpp.git",
                str(llama_cpp_dir)
            ], check=True)
            print("  ✓ llama.cpp cloned")
        except subprocess.CalledProcessError as e:
            print(f"  ❌ Failed to clone llama.cpp: {e}")
            return False
    
    # Build llama.cpp if needed
    quantize_bin = llama_cpp_dir / "quantize"
    if not quantize_bin.exists():
        print("\n🔨 Building llama.cpp...")
        try:
            subprocess.run(["make"], cwd=llama_cpp_dir, check=True)
            print("  ✓ llama.cpp built successfully")
        except subprocess.CalledProcessError as e:
            print(f"  ❌ Failed to build llama.cpp: {e}")
            return False
    
    # Convert to GGUF
    convert_script = llama_cpp_dir / "convert.py"
    if not convert_script.exists():
        print("  ❌ convert.py not found in llama.cpp")
        return False
    
    # Create temporary GGUF file
    temp_gguf = output_file.parent / f"{output_file.stem}_temp.gguf"
    
    print(f"  Converting {model_dir} to GGUF...")
    try:
        subprocess.run([
            sys.executable,
            str(convert_script),
            str(model_dir),
            "--outfile", str(temp_gguf),
            "--outtype", "f16"
        ], check=True)
        print(f"  ✓ Converted to {temp_gguf}")
    except subprocess.CalledProcessError as e:
        print(f"  ❌ Conversion failed: {e}")
        return False
    
    # Quantize to Q4_K_M
    print(f"  Quantizing to Q4_K_M...")
    try:
        subprocess.run([
            str(quantize_bin),
            str(temp_gguf),
            str(output_file),
            "Q4_K_M"
        ], check=True)
        print(f"  ✓ Quantized to {output_file}")
        
        # Remove temporary file
        temp_gguf.unlink()
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ❌ Quantization failed: {e}")
        return False

def main():
    """Main quantization workflow."""
    print("🔧 DeepSeek Coder 1.3B - GGUF Quantization Script")
    print("=" * 50)
    
    # Setup paths
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    models_dir = project_root / "models"
    models_dir.mkdir(exist_ok=True)
    
    model_name = "deepseek-ai/deepseek-coder-1.3b-instruct"
    hf_model_dir = models_dir / "hf_model"
    output_file = models_dir / "deepseek-coder-1.3b-instruct.Q4_K_M.gguf"
    
    # Check if output already exists
    if output_file.exists():
        print(f"\n✓ Quantized model already exists: {output_file}")
        print(f"  Size: {output_file.stat().st_size / (1024**3):.2f} GB")
        response = input("\nDo you want to re-quantize? (y/N): ")
        if response.lower() != 'y':
            print("Exiting.")
            return
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Missing requirements. Please install them and try again.")
        return
    
    # Download HuggingFace model
    if not hf_model_dir.exists():
        if not download_hf_model(model_name, hf_model_dir):
            print("\n❌ Failed to download model.")
            return
    else:
        print(f"\n✓ HuggingFace model already exists: {hf_model_dir}")
    
    # Convert and quantize
    if convert_to_gguf(hf_model_dir, output_file):
        print("\n" + "=" * 50)
        print("✅ Quantization complete!")
        print(f"📁 Model saved to: {output_file}")
        print(f"📊 Size: {output_file.stat().st_size / (1024**3):.2f} GB")
        print("\nYou can now run the backend with this model.")
    else:
        print("\n❌ Quantization failed.")
        print("\nAlternative: Download pre-quantized model:")
        print("  bash scripts/download_model.sh")

if __name__ == "__main__":
    main()
