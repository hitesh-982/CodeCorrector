"""FastAPI backend for Code Corrector application."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import logging

from model_loader import get_model

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Code Corrector API",
    description="Fix buggy Python code using DeepSeek Coder 1.3B",
    version="1.0.0"
)

# Configure CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins in development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CodeFixRequest(BaseModel):
    """Request model for code fixing."""
    code: str = Field(..., description="Buggy Python code to fix", min_length=1)


class CodeFixResponse(BaseModel):
    """Response model for code fixing."""
    fixed_code: str = Field(..., description="Corrected Python code")
    explanation: str = Field(..., description="Explanation of what was fixed")
    unified_diff: str = Field(..., description="Unified diff showing changes")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Code Corrector API",
        "version": "1.0.0",
        "endpoints": {
            "fix": "/fix - POST endpoint to fix buggy code",
            "health": "/health - GET endpoint for health check"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        model = get_model()
        return {
            "status": "healthy",
            "model_loaded": model.model is not None,
            "model_path": str(model.model_path)
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@app.post("/fix", response_model=CodeFixResponse)
async def fix_code(request: CodeFixRequest):
    """Fix buggy Python code.
    
    Args:
        request: CodeFixRequest with buggy code
        
    Returns:
        CodeFixResponse with fixed code, explanation, and diff
        
    Raises:
        HTTPException: If code fixing fails
    """
    try:
        logger.info("Received code fix request")
        
        # Get model instance
        model = get_model()
        
        # Fix the code
        result = model.fix_code(request.code)
        
        logger.info("Code fix completed successfully")
        
        return CodeFixResponse(
            fixed_code=result["fixed_code"],
            explanation=result["explanation"],
            unified_diff=result["unified_diff"]
        )
        
    except FileNotFoundError as e:
        logger.error(f"Model file not found: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"Model not available: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error fixing code: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fix code: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    
    # Load model on startup
    logger.info("Starting Code Corrector API...")
    try:
        model = get_model()
        logger.info("Model loaded successfully!")
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        logger.warning("API will start but /fix endpoint will fail until model is available")
    
    # Run server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
