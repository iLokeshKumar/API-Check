from typing import Optional
from datetime import datetime
from sqlmodel import Field, SQLModel

class ProfileBase(SQLModel):
    username: str = Field(index=True, unique=True)
    full_name: Optional[str] = None
    bio: Optional[str] = None
    public_repos: int = 0
    followers: int = 0
    notes: Optional[str] = None

class Profile(ProfileBase, table=True):
    __tablename__ = "profiles"

    id: Optional[int] = Field(default=None, primary_key=True)
    impact_score: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ProfileCreate(ProfileBase):
    pass

class ProfileRead(ProfileBase):
    id: int
    impact_score: float
    created_at: datetime
    updated_at: datetime

class ProfileUpdate(SQLModel):
    notes: Optional[str] = None
