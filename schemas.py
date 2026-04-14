from pydantic import BaseModel, ConfigDict, EmailStr

class CandidateBase(BaseModel):
    name: str
    email: EmailStr
    role_applied_for: str
    status: str = "Pending Review"


class CandidateCreate(CandidateBase):
    pass


class CandidateUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    role_applied_for: str | None = None
    status: str | None = None


class CandidateResponse(CandidateBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
