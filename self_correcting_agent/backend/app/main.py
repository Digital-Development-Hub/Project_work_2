from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
from .schemas import ValidationRequest, ValidationResponse, AgentIteration
from .agent import create_validation_workflow
import json

app = FastAPI(title="Self-Correcting Data Validation Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/validate", response_model=ValidationResponse)
async def validate_data(request: ValidationRequest):
    try:
        # Create workflow
        workflow = create_validation_workflow(request.data_type, request.max_iterations)
        
        # Initial state
        initial_state = {
            "input_data": request.data,
            "parsed_json": {},
            "validation_errors": [],
            "iteration": 0,
            "max_iterations": request.max_iterations,
            "data_type": request.data_type,
            "messages": []
        }
        
        # Run workflow
        final_state = workflow.invoke(initial_state)
        
        # Build response
        iterations = []
        # Simplified iteration tracking (add proper logging in production)
        iterations.append(AgentIteration(
            iteration=final_state["iteration"],
            input_data=request.data,
            parsed_json=final_state["parsed_json"],
            errors=final_state["validation_errors"],
            status="success" if not final_state["validation_errors"] else "failed"
        ))
        
        success = len(final_state["validation_errors"]) == 0
        success_rate = 95.0 if success else 60.0  # Demo metric
        
        return ValidationResponse(
            success=success,
            iterations=iterations,
            final_data=final_state["parsed_json"] if success else None,
            total_iterations=final_state["iteration"],
            success_rate=success_rate
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.get("/")
async def main():
    return {"status":"welcom"}
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
