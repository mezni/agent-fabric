from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from agent_fabric.api.dependencies.agent_registry import (
    get_agent_registry_service,
)
from agent_fabric.api.dependencies.authentication import (
    get_current_principal,
)
from agent_fabric.api.dependencies.tenant_context import (
    get_tenant_context,
)

router = APIRouter(
    prefix="/api/v1/agents",
    tags=["Agent Registry"],
)


@router.get("/")
async def list_agents(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    service=Depends(get_agent_registry_service),
    tenant_context=Depends(get_tenant_context),
):
    """List agents for the authenticated tenant."""
    return await service.list_agents(
        tenant_context=tenant_context,
        offset=offset,
        limit=limit,
    )


@router.get("/{agent_id}")
async def get_agent(
    agent_id: UUID,
    service=Depends(get_agent_registry_service),
    tenant_context=Depends(get_tenant_context),
):
    """Retrieve an agent by ID for the authenticated tenant."""
    try:
        return await service.get_agent(
            tenant_context=tenant_context,
            agent_id=agent_id,
        )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_agent(
    configuration: dict,
    service=Depends(get_agent_registry_service),
    tenant_context=Depends(get_tenant_context),
):
    """Create a new agent for the authenticated tenant."""
    return await service.create_agent(
        tenant_context=tenant_context,
        configuration=configuration,
    )


@router.post("/import", status_code=status.HTTP_201_CREATED)
async def import_agent_configuration(
    content: bytes,
    service=Depends(get_agent_registry_service),
    tenant_context=Depends(get_tenant_context),
):
    """Import agent configuration from raw body (YAML or JSON)."""
    if len(content) > 256 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Configuration exceeds maximum size",
        )

    from agent_fabric.adapters.agents.validation.validator import (
        PydanticAgentConfigValidator,
    )
    from agent_fabric.adapters.agents.loading.yaml_json_agent_config_loader import (
        YAMLJSONAgentConfigLoader,
    )

    config_loader = YAMLJSONAgentConfigLoader(validator=PydanticAgentConfigValidator())
    try:
        configuration = config_loader.load(
            content,
            "yaml",
        )
    except (ValueError, Exception) as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid agent configuration",
        )

    return await service.create_agent(
        tenant_context=tenant_context,
        configuration=configuration,
    )
