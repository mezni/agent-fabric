from fastapi import APIRouter, Depends, HTTPException, status

from agent_fabric.api.dependencies.authentication import (
    get_current_principal,
    get_current_user,
    get_local_authentication_service,
)
from agent_fabric.api.schemas.authentication import (
    CurrentIdentityResponse,
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
)
from agent_fabric.core.authentication.application.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)
from agent_fabric.core.authentication.application.local_authentication_service import (
    LocalAuthenticationService,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def register(
    request: RegisterRequest,
    service: LocalAuthenticationService = Depends(get_local_authentication_service),
) -> RegisterResponse:
    try:
        user = await service.register(
            email=request.email,
            display_name=request.display_name,
            password=request.password,
        )
    except EmailAlreadyRegisteredError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from None

    return RegisterResponse(
        user_id=str(user.id),
        email=user.email.value,
        display_name=user.display_name,
        status=user.status.name,
    )


@router.post(
    "/login",
    response_model=LoginResponse,
)
async def login(
    request: LoginRequest,
    service: LocalAuthenticationService = Depends(get_local_authentication_service),
) -> LoginResponse:
    try:
        result = await service.login(
            email=request.email,
            password=request.password,
        )
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    return LoginResponse(**result)


@router.get(
    "/me",
    response_model=CurrentIdentityResponse,
)
async def get_me(
    principal: AuthenticatedPrincipal = Depends(get_current_user),
) -> CurrentIdentityResponse:
    return CurrentIdentityResponse(
        principal_id=str(principal.principal_id),
        principal_type=principal.principal_type.value,
    )
