"""Authentication schemas."""

from pydantic import BaseModel, Field


class CurrentIdentityResponse(BaseModel):
    """Response containing the current authenticated principal's identity."""

    principal_id: str
    principal_type: str


class LoginRequest(BaseModel):
    """Request body for user login."""

    email: str
    password: str


class LoginResponse(BaseModel):
    """Response body for user login containing access token."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RegisterRequest(BaseModel):
    """Request body for user registration."""

    email: str
    display_name: str
    password: str = Field(min_length=8)


class RegisterResponse(BaseModel):
    """Response body for user registration."""

    user_id: str
    email: str
    display_name: str
    status: str
