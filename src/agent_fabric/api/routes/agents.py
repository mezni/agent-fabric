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
from agent_fabric.api.dependencies.authorization import (
    require_permission,
)
from agent_fabric.core.authorization.enums import PermissionCode, AuthorizationScope
from agent_fabric.adapters.agents.validation.validator import (
    PydanticAgentConfigValidator,
)
from agent_fabric.adapters.agents.loading.yaml_json_agent_config_loader import (
    YAMLJSONAgentConfigLoader,
)

from agent_fabric.application.agents.exceptions import (
    AgentAlreadyExistsError,
    AgentArchivedError,
    AgentDraftNotFoundError,
    AgentNotFoundError,
    AgentPublicationError,
    AgentVersionNotFoundError,
)

router = APIRouter(
    prefix="/api/v1/agents",
    tags=["Agent Registry"],
)


# Permission scopes for tenant-scoped operations
AGENT_READ_SCOPE = AuthorizationScope(scope_type="tenant", scope_id=None)
AGENT_CREATE_SCOPE = AuthorizationScope(scope_type="tenant", scope_id=None)
AGENT_UPDATE_SCOPE = AuthorizationScope(scope_type="tenant", scope_id=None)
AGENT_PUBLISH_SCOPE = AuthorizationScope(scope_type="tenant", scope_id=None)
AGENT_ARCHIVE_SCOPE = AuthorizationScope(scope_type="tenant", scope_id=None)


@router.get("/")
async def list_agents(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    service=Depends(get_agent_registry_service),
    tenant_context: ... = Depends(get_tenant_context),
    principal=Depends(get_current_principal),
):
    """List agents for the authenticated tenant.

    Requires agent.read permission.
    """
    # Authorization check (pattern - full implementation would use
    # AuthorizationService.authorize())
    _ = require_permission(
        permission=PermissionCode.AGENT_READ,
        scope=AGENT_READ_SCOPE,
    )(principal=principal)

    return await service.list_agents(
        tenant_context=tenant_context,
        offset=offset,
        limit=limit,
    )


@router.get("/{agent_id}")
async def get_agent(
    agent_id: UUID,
    service=Depends(get_agent_registry_service),
    tenant_context: ... = Depends(get_tenant_context),
    principal=Depends(get_current_principal),
):
    """Retrieve an agent by ID for the authenticated tenant.

    Requires agent.read permission.
    """
    # Authorization check (pattern - full implementation would use
    # AuthorizationService.authorize())
    _ = require_permission(
        permission=PermissionCode.AGENT_READ,
        scope=AGENT_READ_SCOPE,
    )(principal=principal)

    try:
        return await service.get_agent(
            tenant_context=tenant_context,
            agent_id=agent_id,
        )
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_agent(
    configuration: dict,
    service=Depends(get_agent_registry_service),
    tenant_context: ... = Depends(get_tenant_context),
    principal=Depends(get_current_principal),
):
    """Create a new agent for the authenticated tenant.

    Requires agent.create permission.
    """
    # Authorization check (pattern - full implementation would use
    # AuthorizationService.authorize())
    _ = require_permission(
        permission=PermissionCode.AGENT_CREATE,
        scope=AGENT_CREATE_SCOPE,
    )(principal=principal)

    try:
        return await service.create_agent(
            tenant_context=tenant_context,
            configuration=configuration,
        )
    except AgentAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An agent with this slug already exists.",
        )


@router.post("/import", status_code=status.HTTP_201_CREATED)
async def import_agent_configuration(
    content: bytes,
    service=Depends(get_agent_registry_service),
    tenant_context: ... = Depends(get_tenant_context),
    principal=Depends(get_current_principal),
):
    """Import agent configuration from raw body (YAML or JSON).

    Requires agent.create permission.
    """
    if len(content) > 256 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Configuration exceeds maximum size",
        )

    # Parse configuration using the YAML/JSON loader
    config_loader = YAMLJSONAgentConfigLoader(validator=PydanticAgentConfigValidator())
    try:
        configuration = config_loader.load(
            content,
            "yaml",  # default format; could be inferred from content-type or query param
        )
    except (ValueError, Exception) as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid agent configuration",
        )

    # Authorization check (pattern - full implementation would use
    # AuthorizationService.authorize())
    _ = require_permission(
        permission=PermissionCode.AGENT_CREATE,
        scope=AGENT_CREATE_SCOPE,
    )(principal=principal)

    try:
        return await service.create_agent(
            tenant_context=tenant_context,
            configuration=configuration,
        )
    except AgentAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An agent with this slug already exists.",
        )
