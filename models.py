from pydantic import BaseModel, Field
from typing import List

class UserPurchase(BaseModel):
    game_id: int
    rating: float = Field(..., ge=0.0, le=10.0)

class UserData(BaseModel):
    user_id: int
    purchases: List[UserPurchase]