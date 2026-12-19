from pydantic import BaseModel, Field
from typing import Optional

class DonationCreate(BaseModel):
    name: str
    city: str
    pincode: str = Field(min_length=6, max_length=6)
    item: str
    quantity: int = Field(gt=0)
    condition: str
    delivery: str
    notes: Optional[str] = None

class NGORequestCreate(BaseModel):
    organization: str
    organization_type: str
    city: str
    pincode: str = Field(min_length=6, max_length=6)
    beneficiaries: int = Field(gt=0)
    item: str
    required_quantity: int = Field(gt=0)
    available_stock: int = Field(default=0, ge=0)
    shortage: int = Field(ge=0)
    urgency: str
    notes: Optional[str] = None
