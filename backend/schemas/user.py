from pydantic import BaseModel, ConfigDict


class UserResponse(BaseModel):

    id: int
    name: str
    username: str
    email: str
    role: str

    model_config = ConfigDict(
        from_attributes=True
    )


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"