"""Model loader for DeepSeek Coder 1.3B using llama-cpp-python with Metal acceleration."""

import os
from pathlib import Path
from typing import Dict
import difflib

try:
    from llama_cpp import Llama
except ImportError:
    print("Warning: llama-cpp-python not installed. Install with: pip install llama-cpp-python")
    Llama = None


class CodeCorrectorModel:
    """Manages model loading and inference for code correction."""
    
    def __init__(self, model_path: str = None):
        """Initialize the model loader.
        
        Args:
            model_path: Path to the GGUF model file. If None, uses default path.
        """
        if model_path is None:
            # Default to models directory
            base_dir = Path(__file__).parent.parent
            model_path = base_dir / "models" / "deepseek-coder-1.3b-instruct.Q4_K_M.gguf"
        
        self.model_path = Path(model_path)
        self.model = None
        
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model file not found at {self.model_path}. "
                f"Please run scripts/download_model.sh first."
            )
    
    def load_model(self):
        """Load the GGUF model with Metal acceleration for M4."""
        if Llama is None:
            raise ImportError("llama-cpp-python is not installed")
        
        print(f"Loading model from {self.model_path}...")
        
        # Configure for M4 Mac with Metal acceleration
        self.model = Llama(
            model_path=str(self.model_path),
            n_ctx=2048,  # Context window
            n_threads=8,  # M4 has 8-10 cores, adjust as needed
            n_gpu_layers=-1,  # Use Metal GPU acceleration (all layers)
            verbose=False,
        )
        
        print("Model loaded successfully with Metal acceleration!")
    
    def create_prompt(self, buggy_code: str) -> str:
        """Create a prompt for code correction.
        
        Args:
            buggy_code: The buggy Python code to fix
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""### Instruction:
You are an expert Python programmer. Fix the bugs in the following Python code and explain what was wrong.

### Buggy Code:
```python
{buggy_code.strip()}
```

### Task:
1. Identify all bugs in the code
2. Provide the corrected code
3. Explain what was wrong and how you fixed it

### Response:
"""
        return prompt
    
    def parse_response(self, response: str) -> Dict[str, str]:
        """Parse the model's response to extract fixed code and explanation.
        
        Args:
            response: Raw model output
            
        Returns:
            Dictionary with 'fixed_code' and 'explanation'
        """
        # Try to extract code blocks
        fixed_code = ""
        explanation = ""
        
        lines = response.strip().split('\n')
        in_code_block = False
        code_lines = []
        explanation_lines = []
        
        for line in lines:
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                continue
            
            if in_code_block:
                code_lines.append(line)
            else:
                explanation_lines.append(line)
        
        fixed_code = '\n'.join(code_lines).strip()
        explanation = '\n'.join(explanation_lines).strip()
        
        # Fallback: if no code block found, try to extract from response
        if not fixed_code:
            # Look for common patterns
            if "Fixed Code:" in response or "Corrected Code:" in response:
                parts = response.split("Fixed Code:" if "Fixed Code:" in response else "Corrected Code:")
                if len(parts) > 1:
                    fixed_code = parts[1].strip()
            else:
                # Use the entire response as fixed code
                fixed_code = response.strip()
        
        if not explanation:
            explanation = "Code has been corrected."
        
        return {
            "fixed_code": fixed_code,
            "explanation": explanation
        }
    
    def generate_diff(self, buggy_code: str, fixed_code: str) -> str:
        """Generate a unified diff between buggy and fixed code.
        
        Args:
            buggy_code: Original buggy code
            fixed_code: Corrected code
            
        Returns:
            Unified diff string
        """
        buggy_lines = buggy_code.splitlines(keepends=True)
        fixed_lines = fixed_code.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            buggy_lines,
            fixed_lines,
            fromfile='buggy_code.py',
            tofile='fixed_code.py',
            lineterm=''
        )
        
        return ''.join(diff)
    
    def fix_code(self, buggy_code: str) -> Dict[str, str]:
        """Fix buggy Python code and return corrected version with explanation.
        
        Args:
            buggy_code: The buggy Python code
            
        Returns:
            Dictionary with 'fixed_code', 'explanation', and 'unified_diff'
        """
        if self.model is None:
            self.load_model()
        
        # Create prompt
        prompt = self.create_prompt(buggy_code)
        
        # Generate response
        print("Generating fix...")
        response = self.model(
            prompt,
            max_tokens=1024,
            temperature=0.2,  # Lower temperature for more deterministic output
            top_p=0.95,
            stop=["###", "\n\n\n"],  # Stop tokens
            echo=False
        )
        
        # Extract text from response
        generated_text = response['choices'][0]['text']
        
        # Parse response
        parsed = self.parse_response(generated_text)
        fixed_code = parsed['fixed_code']
        explanation = parsed['explanation']
        
        # Generate diff
        unified_diff = self.generate_diff(buggy_code, fixed_code)
        
        return {
            "fixed_code": fixed_code,
            "explanation": explanation,
            "unified_diff": unified_diff
        }


# Global model instance
_model_instance = None

def get_model() -> CodeCorrectorModel:
    """Get or create the global model instance."""
    global _model_instance
    if _model_instance is None:
        _model_instance = CodeCorrectorModel()
        _model_instance.load_model()
    return _model_instance
