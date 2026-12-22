from fastapi import APIRouter

router = APIRouter()


@router.get("/", tags=["Platform"])
async def root() -> dict[str, str]:
    return {
        "service": "agent-fabric-backend",
        "message": "Agent Fabric API",
    }
