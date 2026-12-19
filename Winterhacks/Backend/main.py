from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine
import models
from routers.donations import router as donation_router
from routers.ngo_requests import router as ngo_request_router

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="WarmConnect API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(donation_router)
app.include_router(ngo_request_router)

@app.get("/")
def home():
    return {"message": "WarmConnect Backend is running!"}

@app.get("/health")
def health():
    return {"status": "Database connected"}
