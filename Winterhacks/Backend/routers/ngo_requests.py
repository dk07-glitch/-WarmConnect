from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import NGORequest
from schemas import NGORequestCreate

router = APIRouter(
    prefix="/api/ngo-requests",
    tags=["NGO Requests"]
)

@router.post("/")
def create_ngo_request(
    request: NGORequestCreate,
    db: Session = Depends(get_db)
):
    new_request = NGORequest(**request.model_dump())

    db.add(new_request)
    db.commit()
    db.refresh(new_request)

    return {
        "message": "NGO request submitted successfully",
        "request_id": new_request.id,
        "status": new_request.status
    }

@router.get("/")
def get_ngo_requests(db: Session = Depends(get_db)):
    return db.query(NGORequest).order_by(
        NGORequest.id.desc()
    ).all()