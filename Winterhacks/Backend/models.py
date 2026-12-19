from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from database import Base


class Donation(Base):
    __tablename__ = "donations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    pincode = Column(String(6), nullable=False)
    item = Column(String(50), nullable=False)
    quantity = Column(Integer, nullable=False)
    condition = Column(String(50), nullable=False)
    delivery = Column(String(50), nullable=False)
    notes = Column(Text, nullable=True)
    status = Column(String(30), default="Pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class NGORequest(Base):
    __tablename__ = "ngo_requests"

    id = Column(Integer, primary_key=True, index=True)
    organization = Column(String(150), nullable=False)
    organization_type = Column(String(50), nullable=False)
    city = Column(String(100), nullable=False)
    pincode = Column(String(6), nullable=False)
    beneficiaries = Column(Integer, nullable=False)
    item = Column(String(50), nullable=False)
    required_quantity = Column(Integer, nullable=False)
    available_stock = Column(Integer, default=0)
    shortage = Column(Integer, nullable=False)
    urgency = Column(String(30), nullable=False)
    notes = Column(Text, nullable=True)
    status = Column(String(30), default="Pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())