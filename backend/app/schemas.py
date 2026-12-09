from typing import Literal
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class RegisterIn(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=10, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class JobIn(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    description: str = Field(min_length=100, max_length=5000)
    required_skills: list[str] = Field(min_length=1, max_length=50)
    preferred_skills: list[str] = Field(default_factory=list, max_length=50)
    experience_years: int = Field(ge=0, le=40)
    education: str = Field(default="", max_length=240)
    certifications: str = Field(default="", max_length=500)
    location: str = Field(default="", max_length=160)
    employment_type: Literal["Full-time", "Part-time", "Internship"] = "Full-time"

class JobOut(JobIn):
    id: int
    model_config = ConfigDict(from_attributes=True)
