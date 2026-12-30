from pydantic import BaseModel, Field
class ForecastRequest(BaseModel):
    flower: str = Field(min_length=1, max_length=80)
    market: str = Field(min_length=1, max_length=100)
    horizon_days: int = Field(default=3, ge=1, le=14)
