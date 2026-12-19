from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Donation
from schemas import DonationCreate

router = APIRouter(prefix="/api/donations", tags=["Donations"])


@router.post("/")
def create_donation(
    donation: DonationCreate,
    db: Session = Depends(get_db)
):
    new_donation = Donation(**donation.model_dump())

    db.add(new_donation)
    db.commit()
    db.refresh(new_donation)

    return {
        "message": "Donation submitted successfully",
        "donation_id": new_donation.id,
        "status": new_donation.status
    }


@router.get("/")
def get_donations(db: Session = Depends(get_db)):
    return db.query(Donation).order_by(
        Donation.id.desc()
    ).all()