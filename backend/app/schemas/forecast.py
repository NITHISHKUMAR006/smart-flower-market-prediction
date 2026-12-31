"""Validated request models for forecast endpoints."""
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ForecastRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    flower: str = Field(min_length=1, max_length=80, examples=["Jasmine"])
    market: str = Field(min_length=1, max_length=100, examples=["Salem"])
    horizon_days: int = Field(default=3, ge=1, le=14)

    @field_validator("flower", "market")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("value must not be blank")
        return value
