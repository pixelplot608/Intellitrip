"""
Chatbot API: chat/itinerary — detect language (Sarvam), translate to English, Ollama LLM, return trip_preview.
Does not modify existing planner, DB, or routes.
"""
from fastapi import APIRouter
from pydantic import BaseModel

from app.services.sarvam_service import detect_language, translate_to_english
from app.services.ollama_service import generate_trip_from_chat

router = APIRouter(prefix="/chat", tags=["chatbot"])


class ChatItineraryRequest(BaseModel):
    message: str = ""


class TripPreview(BaseModel):
    destination: str = ""
    days: str = ""   # frontend may show as "3" or "3 days"
    budget: str = "" # "20000" or "Low"
    people: str = ""
    interests: list[str] = []


class ChatItineraryResponse(BaseModel):
    reply: str = ""
    trip_preview: TripPreview = TripPreview()


@router.post("/itinerary", response_model=ChatItineraryResponse)
def post_chat_itinerary(body: ChatItineraryRequest):
    """
    Process user message: detect language (Sarvam), translate to English, run Ollama, return reply + trip_preview.
    """
    message = (body.message or "").strip()
    if not message:
        return ChatItineraryResponse(
            reply="Describe your trip in a few words, e.g. '3 day Goa trip budget 20000'.",
            trip_preview=TripPreview(),
        )
    # 1) Detect language (Sarvam)
    lang = detect_language(message)
    # 2) Translate to English if not already
    text_en = translate_to_english(message, source_language_code=lang or None)
    # 3) Ollama: extract structured trip
    result = generate_trip_from_chat(text_en)
    reply = result.get("reply") or "Got it! Would you like me to generate a full itinerary?"
    dest = result.get("destination") or ""
    days = result.get("days") or 0
    budget = result.get("budget") or 0
    people = result.get("people") or 1
    interests = result.get("interests") or []
    trip_preview = TripPreview(
        destination=dest,
        days=str(days) if days else "",
        budget=str(budget) if budget else ("Low" if "cheap" in text_en.lower() or "budget" in text_en.lower() else ""),
        people=str(people),
        interests=interests,
    )
    return ChatItineraryResponse(reply=reply, trip_preview=trip_preview)
