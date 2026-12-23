from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from agent_fabric.core.identity.value_objects.email import Email


class RegisterRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=False)

    email: str = Field(min_length=3, max_length=254)
    display_name: str = Field(min_length=1, max_length=150)
    password: str = Field(min_length=12, max_length=1024)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return Email(value).value

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Display name cannot be empty.")
        return normalized


class RegisterResponse(BaseModel):
    user_id: UUID
    email: str
    display_name: str
    status: str


class LoginRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=False)

    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=1024)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return Email(value).value


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int


class CurrentIdentityResponse(BaseModel):
    principal_id: UUID
    principal_type: str
