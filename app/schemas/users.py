from pydantic import BaseModel, Field, EmailStr, ConfigDict

class UserCreate(BaseModel):
    username : str = Field(min_length=6, max_length=30)
    email: EmailStr
    password : str = Field(min_length=8)

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password : str = Field(min_length=8)

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
