from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StaffCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    staff_name: str = Field(min_length=4, max_length=50)
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)
    role: Literal["manager", "salesperson"]


class StaffUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    staff_name: str | None = Field(default=None, min_length=1, max_length=100)
    role: Literal["manager", "salesperson"] | None = None
    is_active: bool | None = None


class ResetPassword(BaseModel):
    new_password: str = Field(min_length=8)


class StaffOut(BaseModel):
    staff_uid: int
    staff_name: str
    username: str | None
    role: str
    is_active: bool
