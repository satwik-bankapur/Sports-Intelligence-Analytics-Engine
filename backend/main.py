from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import router as api_router

app = FastAPI(
    title="Sports Intelligence System",
    description=(
        "Multi-Agent AI Sports Analytics Platform. "
        "Orchestrates 8 specialized LLM agents with weighted synthesis, "
        "adversarial validation, and self-correcting memory to analyze "
        "football matches for market inefficiencies."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


@app.get("/health")
def health_check():
    """System health check."""
    return {
        "status": "online",
        "agents": 8,
        "gates": [
            "context_veto",
            "value_veto",
            "trap_veto",
            "trap_kill",
            "consensus_scrutiny",
            "da_gate",
        ],
    }
