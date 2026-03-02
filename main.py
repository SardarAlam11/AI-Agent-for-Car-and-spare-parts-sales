"""
Abdul Gani Motors – AI Chatbot Backend
Free Version: Uses Ollama (local LLM) or falls back to rule-based responses
No paid APIs required for the free tier.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import json, os, datetime
from pathlib import Path

# ── Import sub-modules (all in same folder) ──────────────────────────────────
from chatbot_engine import ChatbotEngine
from lead_manager import LeadManager
from car_database import CarDatabase

app = FastAPI(title="Abdul Gani Motors Chatbot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Singletons ───────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent      # C:\abdul gani motors

car_db   = CarDatabase()
lead_mgr = LeadManager(data_dir=BASE_DIR)
engine   = ChatbotEngine(car_db, lead_mgr)

# Serve HTML files directly from the same folder
app.mount("/static", StaticFiles(directory=str(BASE_DIR)), name="static")

# ── Schemas ──────────────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    session_id: str
    message: str
    language: str = "en"

class LeadRequest(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    car_model: str
    preferred_date: str
    preferred_time: str
    source: str = "chatbot"

class FeedbackRequest(BaseModel):
    session_id: str
    rating: int
    comment: Optional[str] = None

# ── Routes ───────────────────────────────────────────────────────────────────
@app.get("/")
async def serve_widget():
    return FileResponse(str(BASE_DIR / "chat-widget.html"))

@app.get("/admin")
async def serve_admin():
    return FileResponse(str(BASE_DIR / "admin-dashboard.html"))

@app.post("/api/chat")
async def chat(req: ChatRequest):
    try:
        response = engine.process(req.session_id, req.message, req.language)
        return {"status": "ok", "response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/book-test-drive")
async def book_test_drive(req: LeadRequest):
    lead_id = lead_mgr.save_lead(req.dict())
    return {"status": "booked", "lead_id": lead_id, "message": "Test drive booked! Our team will call you within 24 hours."}

@app.get("/api/cars")
async def get_cars(budget_max: Optional[int] = None, fuel: Optional[str] = None, seats: Optional[int] = None):
    return car_db.search(budget_max=budget_max, fuel=fuel, seats=seats)

@app.get("/api/cars/compare")
async def compare_cars(models: str):
    model_list = [m.strip() for m in models.split(",")]
    return car_db.compare(model_list)

@app.get("/api/showrooms")
async def get_showrooms():
    showrooms_file = BASE_DIR / "showrooms.json"
    if showrooms_file.exists():
        with open(showrooms_file) as f:
            return json.load(f)
    return []

@app.post("/api/feedback")
async def submit_feedback(req: FeedbackRequest):
    lead_mgr.save_feedback(req.dict())
    return {"status": "ok", "message": "Thank you for your feedback!"}

@app.get("/api/leads")
async def get_leads():
    return lead_mgr.get_all_leads()

@app.get("/api/stats")
async def get_stats():
    return lead_mgr.get_stats()

@app.get("/api/health")
async def health():
    return {"status": "ok", "timestamp": datetime.datetime.utcnow().isoformat()}

@app.patch("/api/leads/{lead_id}")
async def update_lead_status(lead_id: str, status: str):
    lead_mgr.update_lead_status(lead_id, status)
    return {"status": "updated"}

# ── Dev server ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*50)
    print("  🚗 Abdul Gani Motors Chatbot")
    print("="*50)
    print("  Chat widget:  http://localhost:8000")
    print("  Admin panel:  http://localhost:8000/admin")
    print("  API docs:     http://localhost:8000/docs")
    print("="*50 + "\n")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
