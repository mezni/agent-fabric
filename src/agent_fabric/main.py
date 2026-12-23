from fastapi import FastAPI

app = FastAPI(
    title="Agent Fabric",
    description="Enterprise Agent Execution Platform",
    version="0.1.0",
)


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "application": "agent-fabric",
    }


@app.get("/", tags=["System"])
async def root() -> dict[str, str]:
    return {
        "name": "Agent Fabric",
        "version": "0.1.0",
    }
