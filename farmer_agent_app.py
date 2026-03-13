# Keep these imports (remove duplicates)
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends, status, Request, Response, Query
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from typing import Dict, Optional, List, Union, Tuple
from datetime import datetime, timedelta
import os
import json
import base64
import hashlib
import time
import aiofiles
import requests
import google.generativeai as genai
from dotenv import load_dotenv
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from enum import Enum, auto
import traceback
import random
from dataclasses import dataclass
import math

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# ---------- GEMINI CLIENT SETUP ----------
import google.generativeai as genai

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise RuntimeError("GOOGLE_API_KEY not found in environment (.env)")

# Configure Gemini
genai.configure(api_key=GOOGLE_API_KEY)

# ---------- CONFIG ----------
DATA_GOV_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"
DATA_GOV_API_KEY = os.getenv("DATA_GOV_API_KEY")
if not DATA_GOV_API_KEY:
    print("Warning: DATA_GOV_API_KEY not found. Market prices will use mock data.")
    DATA_GOV_API_KEY = None

DATA_GOV_BASE = "https://api.data.gov.in/resource"

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ID Verification Constants
class DocumentType(str, Enum):
    AADHAAR = "aadhaar"
    LAND_RECORD = "land_record"
    RATION_CARD = "ration_card"
    CASTE_CERTIFICATE = "caste_certificate"

ALLOWED_ID_TYPES = [t.value for t in DocumentType]
ALLOWED_FILE_TYPES = {"image/jpeg", "image/png", "application/pdf"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# Rate limiting tracking
RATE_LIMIT_TRACKER = {
    "quota_exceeded": False,
    "quota_reset_time": None,
    "request_count": 0,
    "last_reset": datetime.utcnow()
}

# ---------- APP SETUP ----------
app = FastAPI(title="FarmerAgent")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development only, restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- IN-MEMORY USER DATABASE ----------
USERS_DB = {}
SUBSCRIPTIONS_DB = {}
PRICE_ALERTS_DB = {}
SCHEME_NOTIFICATIONS_DB = {}
NOTIFICATIONS_DB = {}
user_profiles = {}  # For storing document verification data

# User profile model
class UserProfile(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    state: Optional[str] = None
    category: Optional[str] = None
    is_farmer: Optional[bool] = None
    land_size: Optional[float] = None
    income_group: Optional[str] = None
    documents_uploaded: Dict[DocumentType, bool] = {doc_type: False for doc_type in DocumentType}
    last_updated: Optional[datetime] = None

# ---------- CACHE ----------
# MARKET_CACHE will store data as {"commodity_state": {"updated_at": datetime, "records": [...]}}
MARKET_CACHE = {}
SCHEMES_CACHE = {"updated_at": None, "summary": None, "raw": None}

# ---------- LAZY IMPORTS FOR TTS/STT ----------
_stt_model = None
_gtts_available = False
_whisper_available = False

try:
    from gtts import gTTS
    _gtts_available = True
except ImportError:
    print("Warning: gTTS not installed. TTS endpoint will be disabled.")

try:
    from faster_whisper import WhisperModel
    _whisper_available = True
except ImportError:
    print("Warning: faster-whisper not installed. STT endpoint will be disabled.")

# ---------- HELPERS ----------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

async def save_upload_file(upload: UploadFile, dest_folder=UPLOAD_DIR):
    ext = os.path.splitext(upload.filename)[1] or ""
    fname = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{os.urandom(6).hex()}{ext}"
    path = os.path.join(dest_folder, fname)
    async with aiofiles.open(path, "wb") as f:
        content = await upload.read()
        await f.write(content)
    return path

def check_rate_limit():
    """Check if we're within rate limits"""
    global RATE_LIMIT_TRACKER
    
    # Reset daily counter
    now = datetime.utcnow()
    if (now - RATE_LIMIT_TRACKER["last_reset"]).total_seconds() > 86400:  # 24 hours
        RATE_LIMIT_TRACKER["request_count"] = 0
        RATE_LIMIT_TRACKER["last_reset"] = now
        RATE_LIMIT_TRACKER["quota_exceeded"] = False
        RATE_LIMIT_TRACKER["quota_reset_time"] = None
    
    # Check if quota exceeded
    if RATE_LIMIT_TRACKER["quota_exceeded"]:
        if RATE_LIMIT_TRACKER["quota_reset_time"] and now < RATE_LIMIT_TRACKER["quota_reset_time"]:
            seconds_left = (RATE_LIMIT_TRACKER["quota_reset_time"] - now).total_seconds()
            raise HTTPException(
                status_code=429,
                detail=f"API quota exceeded. Please try again in {int(seconds_left)} seconds. Consider upgrading your Gemini API plan for higher limits."
            )
        else:
            RATE_LIMIT_TRACKER["quota_exceeded"] = False
    
    return True

def call_gemini_text(prompt: str, model_name: str = "gemini-2.5-flash"):
    """Call Gemini API for text generation with quota handling"""
    try:
        check_rate_limit()
        
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        RATE_LIMIT_TRACKER["request_count"] += 1
        return response.text
            
    except Exception as e:
        error_msg = str(e)
        
        # Handle quota exceeded error
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower():
            RATE_LIMIT_TRACKER["quota_exceeded"] = True
            
            # Try to extract retry time
            if "retry in" in error_msg.lower():
                try:
                    import re
                    match = re.search(r'retry in (\d+\.?\d*)s', error_msg)
                    if match:
                        retry_seconds = float(match.group(1))
                        RATE_LIMIT_TRACKER["quota_reset_time"] = datetime.utcnow() + timedelta(seconds=retry_seconds)
                except:
                    RATE_LIMIT_TRACKER["quota_reset_time"] = datetime.utcnow() + timedelta(hours=24)
            else:
                RATE_LIMIT_TRACKER["quota_reset_time"] = datetime.utcnow() + timedelta(hours=24)
            
            raise HTTPException(
                status_code=429,
                detail="Gemini API quota exceeded. Free tier allows 50 requests per day. Please try again later or upgrade your API plan at https://ai.google.dev/pricing"
            )
        
        print(f"Gemini API error: {error_msg}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"AI service error: {error_msg}")

def call_gemini_vision(prompt: str, image_data: bytes, mime_type: str = "image/jpeg", model_name: str = "gemini-2.5-flash"):
    """Call Gemini API with image"""
    try:
        check_rate_limit()
        
        from PIL import Image
        import io
        
        image = Image.open(io.BytesIO(image_data))
        model = genai.GenerativeModel(model_name)
        response = model.generate_content([prompt, image])
        RATE_LIMIT_TRACKER["request_count"] += 1
        return response.text
            
    except Exception as e:
        error_msg = str(e)
        
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower():
            RATE_LIMIT_TRACKER["quota_exceeded"] = True
            RATE_LIMIT_TRACKER["quota_reset_time"] = datetime.utcnow() + timedelta(hours=24)
            
            raise HTTPException(
                status_code=429,
                detail="Gemini API quota exceeded. Free tier allows 50 requests per day. Please try again later or upgrade your API plan."
            )
        
        print(f"Vision API error: {error_msg}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Vision API failed: {error_msg}")

def get_stt_model(model_size="small", device="cpu"):
    if not _whisper_available:
        raise RuntimeError("faster-whisper not installed")
    
    global _stt_model
    if _stt_model is None:
        _stt_model = WhisperModel(
            model_size, 
            device=device, 
            compute_type="int8" if device == "cpu" else "float16"
        )
    return _stt_model

def get_mock_market_data(commodity: str, state: Optional[str] = None):
    """Generate mock market data for testing with state-specific data"""
    states = {
        "karnataka": ["Bangalore", "Mysore", "Hubli", "Mangalore"],
        "andhra pradesh": ["Vijayawada", "Guntur", "Nellore", "Kurnool"],
        "tamil nadu": ["Chennai", "Coimbatore", "Madurai", "Salem"],
        "maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik"],
        "punjab": ["Amritsar", "Ludhiana", "Jalandhar", "Patiala"],
        "gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot"],
        "rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota"],
        "west bengal": ["Kolkata", "Asansol", "Siliguri", "Durgapur"],
        "uttar pradesh": ["Lucknow", "Kanpur", "Varanasi", "Agra"],
        "bihar": ["Patna", "Gaya", "Bhagalpur", "Muzaffarpur"]
    }
    
    base_prices = {
        "wheat": (2000, 2500),
        "rice": (2500, 3500),
        "maize": (1500, 2000),
        "onion": (1000, 2000),
        "potato": (800, 1500),
        "tomato": (1200, 2500)
    }
    
    # If state is provided but not in our mock data, use a default state
    if state and state.lower() not in states:
        state = "karnataka"  # Default state
    
    # If no state provided, use all states
    selected_states = [state.lower()] if state else states.keys()
    
    records = []
    for state_name in selected_states:
        for i, city in enumerate(states[state_name]):
            base = base_prices.get(commodity.lower(), (1000, 2000))
            price = random.randint(base[0], base[1])
            records.append({
                "state": state_name.title(),
                "district": city,
                "market": f"{city} APMC",
                "commodity": commodity.capitalize(),
                "variety": "Good Quality",
                "min_price": str(round(price * 0.9, 2)),
                "max_price": str(round(price * 1.1, 2)),
                "modal_price": str(price),
                "price_date": (datetime.utcnow() - timedelta(days=random.randint(0, 7))).strftime("%Y-%m-%d")
            })
    
    return records

def evaluate_alert_condition(alert: dict, latest_price: float) -> bool:
    try:
        if alert.get("alert_type") == "above":
            return latest_price >= float(alert.get("threshold", 0))
        if alert.get("alert_type") == "below":
            return latest_price <= float(alert.get("threshold", 0))
    except Exception:
        return False
    return False

def add_notification(phone: str, title: str, message: str, meta: Optional[dict] = None):
    notification = {
        "id": f"n_{int(datetime.utcnow().timestamp())}_{os.urandom(3).hex()}",
        "title": title,
        "message": message,
        "read": False,
        "created_at": datetime.utcnow().isoformat(),
        "meta": meta or {}
    }
    if phone not in NOTIFICATIONS_DB:
        NOTIFICATIONS_DB[phone] = []
    NOTIFICATIONS_DB[phone].insert(0, notification)
    return notification

# ---------- MODELS ----------
class SignupReq(BaseModel):
    name: str
    phone: str
    state: str
    district: str
    password: str

class LoginReq(BaseModel):
    phone: str
    password: str

class ChatReq(BaseModel):
    text: str
    lang: Optional[str] = None

class SubscribeReq(BaseModel):
    phone: str
    commodity: str

class PriceAlertReq(BaseModel):
    phone: str
    commodity: str
    state: str
    threshold: float
    alert_type: str

class SchemeNotificationReq(BaseModel):
    phone: str
    categories: list
    frequency: str

class IDVerificationRequest(BaseModel):
    document_type: str = Field(..., description="Type of document to verify")
    phone: str = Field(..., description="User's phone number")

# ---------- AUTHENTICATION ENDPOINTS ----------

@app.post("/auth/signup")
async def signup(req: SignupReq):
    try:
        if not all([req.name, req.phone, req.state, req.district, req.password]):
            raise HTTPException(status_code=400, detail="All fields are required")
        
        if len(req.password) < 6:
            raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
        
        if req.phone in USERS_DB:
            raise HTTPException(status_code=400, detail="Phone number already registered")
        
        USERS_DB[req.phone] = {
            "name": req.name,
            "phone": req.phone,
            "state": req.state,
            "district": req.district,
            "password_hash": hash_password(req.password),
            "created_at": datetime.utcnow().isoformat()
        }
        
        return {
            "success": True,
            "message": "Account created successfully",
            "user": {
                "name": req.name,
                "phone": req.phone,
                "state": req.state,
                "district": req.district
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Signup failed: {str(e)}")

@app.post("/auth/login")
async def login(req: LoginReq):
    try:
        if req.phone not in USERS_DB:
            raise HTTPException(status_code=401, detail="Invalid phone number or password")
        
        user = USERS_DB[req.phone]
        
        if not verify_password(req.password, user["password_hash"]):
            raise HTTPException(status_code=401, detail="Invalid phone number or password")
        
        return {
            "success": True,
            "message": "Login successful",
            "user": {
                "name": user["name"],
                "phone": user["phone"],
                "state": user["state"],
                "district": user["district"]
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

# ---------- SUBSCRIPTION ENDPOINTS ----------

@app.post("/subscribe")
async def subscribe(req: SubscribeReq):
    try:
        if req.phone not in SUBSCRIPTIONS_DB:
            SUBSCRIPTIONS_DB[req.phone] = []
        
        existing = [s for s in SUBSCRIPTIONS_DB[req.phone] if s["commodity"] == req.commodity]
        if existing:
            return {"message": "Already subscribed to this commodity", "subscription": existing[0]}
        
        subscription = {
            "commodity": req.commodity,
            "subscribed_at": datetime.utcnow().isoformat()
        }
        
        SUBSCRIPTIONS_DB[req.phone].append(subscription)
        
        return {
            "success": True,
            "message": f"Subscribed to {req.commodity} updates",
            "subscription": subscription
        }
    
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Subscription failed: {str(e)}")

@app.post("/price-alerts")
async def create_price_alert(req: PriceAlertReq):
    try:
        alert_id = f"{req.phone}_{req.commodity}_{int(datetime.utcnow().timestamp())}"
        
        alert = {
            "id": alert_id,
            "phone": req.phone,
            "commodity": req.commodity,
            "state": req.state,
            "threshold": req.threshold,
            "alert_type": req.alert_type,
            "active": True,
            "created_at": datetime.utcnow().isoformat()
        }
        
        PRICE_ALERTS_DB[alert_id] = alert
        
        return {
            "success": True,
            "message": "Price alert created",
            "alert": alert
        }
    
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Alert creation failed: {str(e)}")

@app.post("/scheme-notifications")
async def subscribe_scheme_notifications(req: SchemeNotificationReq):
    try:
        SCHEME_NOTIFICATIONS_DB[req.phone] = {
            "categories": req.categories,
            "frequency": req.frequency,
            "subscribed_at": datetime.utcnow().isoformat()
        }
        
        return {
            "success": True,
            "message": "Subscribed to scheme notifications",
            "subscription": SCHEME_NOTIFICATIONS_DB[req.phone]
        }
    
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Subscription failed: {str(e)}")

# ---------- CORE ENDPOINTS ----------

@app.get("/")
async def root():
    return {
        "status": "ok",
        "time": datetime.utcnow().isoformat(),
        "services": {
            "tts": _gtts_available,
            "stt": _whisper_available,
            "gemini": True
        },
        "stats": {
            "total_users": len(USERS_DB),
            "active_subscriptions": sum(len(v) for v in SUBSCRIPTIONS_DB.values()),
            "active_alerts": len([a for a in PRICE_ALERTS_DB.values() if a["active"]])
        },
        "api_status": {
            "quota_exceeded": RATE_LIMIT_TRACKER["quota_exceeded"],
            "requests_today": RATE_LIMIT_TRACKER["request_count"],
            "quota_reset_time": RATE_LIMIT_TRACKER["quota_reset_time"].isoformat() if RATE_LIMIT_TRACKER["quota_reset_time"] else None
        }
    }

@app.post("/voice-to-text")
async def voice_to_text(file: UploadFile = File(...), hint_lang: Optional[str] = Form(None)):
    if not _whisper_available:
        raise HTTPException(status_code=501, detail="Speech-to-text not available")
    
    path = await save_upload_file(file)
    try:
        model = get_stt_model("small", device="cpu")
        segments, info = model.transcribe(path, beam_size=5, language=hint_lang, vad_filter=True)
        text = " ".join([seg.text.strip() for seg in segments]).strip()
        
        return {"text": text, "language": info.language if hasattr(info, "language") else None}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"STT failed: {str(e)}")
    finally:
        try:
            os.remove(path)
        except:
            pass

@app.post("/text-to-speech")
async def text_to_speech(text: str = Form(...), lang: Optional[str] = Form("hi")):
    if not _gtts_available:
        raise HTTPException(status_code=501, detail="Text-to-speech not available")
    
    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        fname = f"tts_{int(datetime.utcnow().timestamp())}.mp3"
        out_path = os.path.join(UPLOAD_DIR, fname)
        tts.save(out_path)
        
        return FileResponse(out_path, media_type="audio/mpeg", filename=fname)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"TTS failed: {str(e)}")

@app.post("/chat")
async def chat(req: ChatReq):
    try:
        lang_instructions = {
            "hi": "Respond in Hindi (हिंदी)",
            "ta": "Respond in Tamil (தமிழ்)",
            "te": "Respond in Telugu (తెలుగు)",
            "kn": "Respond in Kannada (ಕನ್ನಡ)",
            "ml": "Respond in Malayalam (മലയാളം)",
            "bn": "Respond in Bengali (বাংলা)",
            "mr": "Respond in Marathi (मराठी)",
            "gu": "Respond in Gujarati (ગુજરાતી)",
            "pa": "Respond in Punjabi (ਪੰਜਾਬੀ)",
            "en": "Respond in English"
        }
        
        lang_instr = lang_instructions.get(req.lang, "Respond in the same language as the user's input.") if req.lang else "Respond in the same language as the user's input."
        
        system_prompt = (
            "You are an expert agronomy assistant for small farmers in India. "
            "Provide practical, actionable advice in simple language that farmers can understand. "
            "Keep answers concise (3-5 sentences) unless more detail is specifically requested. "
            f"{lang_instr}"
        )
        
        full_prompt = f"{system_prompt}\n\nFarmer's Question: {req.text}\n\nAssistant:"
        
        reply = call_gemini_text(full_prompt)
        return {"reply": reply}
    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

@app.post("/diagnose-image")
async def diagnose_image(file: UploadFile = File(...), crop: Optional[str] = Form(None), lang: Optional[str] = Form("en")):
    path = await save_upload_file(file)
    
    try:
        with open(path, "rb") as f:
            image_data = f.read()
        
        mime_type = file.content_type or "image/jpeg"
        if not mime_type.startswith("image/"):
            mime_type = "image/jpeg"
        
        lang_names = {
            "hi": "Hindi (हिंदी)", "ta": "Tamil (தமிழ்)", "te": "Telugu (తెలుగు)",
            "kn": "Kannada (ಕನ್ನಡ)", "ml": "Malayalam (മലയാളം)", "bn": "Bengali (বাংলা)",
            "mr": "Marathi (मराठी)", "gu": "Gujarati (ગુજરાતી)", "pa": "Punjabi (ਪੰਜਾਬੀ)",
            "en": "English"
        }
        
        lang_name = lang_names.get(lang, "English")
        
        lang_instr = f"Respond in {lang_name} language."
        crop_context = f"The crop type is: {crop}. " if crop else ""
        
        prompt = (
            f"You are an expert plant pathologist helping Indian farmers. {lang_instr}\n\n"
            f"{crop_context}"
            "Analyze this crop/plant image and provide:\n"
            "1. Health Status: Is the plant healthy or diseased?\n"
            "2. Disease Identification: If diseased, what is the likely disease (common name)?\n"
            "3. Confidence Level: How confident are you (high/medium/low)?\n"
            "4. Simple Treatment: 3 practical steps the farmer can take immediately\n"
            "5. Prevention: 2 preventive measures for future\n"
            "6. Additional Action: Should they consult an expert?\n\n"
            "Keep language simple and practical for farmers."
        )
        
        diagnosis = call_gemini_vision(prompt, image_data, mime_type)
        
        return {"diagnosis": diagnosis, "crop": crop, "language": lang, "timestamp": datetime.utcnow().isoformat()}
        
    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Image diagnosis failed: {str(e)}")
    finally:
        try:
            os.remove(path)
        except:
            pass

@app.get("/market-prices")
async def market_prices(commodity: str = "wheat", state: Optional[str] = None, mandi: Optional[str] = None, force_refresh: bool = False):
    global MARKET_CACHE
    
    # Create a cache key that includes both commodity and state
    cache_key = f"{commodity.lower()}_{state.lower() if state else 'all'}"
    now = datetime.utcnow()
    
    # Check cache validity
    cache_entry = MARKET_CACHE.get(cache_key, {})
    cache_valid = (
        cache_entry.get("updated_at") and 
        (now - cache_entry["updated_at"]) < timedelta(minutes=30) and
        not force_refresh
    )
    
    if cache_valid and cache_entry.get("records"):
        return {
            "source": "data.gov.in (cached)",
            "commodity": commodity,
            "state": state,
            "fetched_at": cache_entry["updated_at"].isoformat(),
            "records": cache_entry["records"]
        }
    
    # If not using cache, fetch fresh data
    if DATA_GOV_API_KEY:
        try:
            url = f"{DATA_GOV_BASE}/{DATA_GOV_RESOURCE_ID}"
            params = {
                "api-key": DATA_GOV_API_KEY,
                "format": "json",
                "limit": 100,
                "filters[commodity]": commodity
            }
            
            if state:
                params["filters[state]"] = state
            if mandi:
                params["filters[market]"] = mandi
            
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            records = data.get("records") or data.get("data") or []
            
            if records:
                # Update cache with new data
                MARKET_CACHE[cache_key] = {
                    "updated_at": now,
                    "records": records
                }
                return {
                    "source": "data.gov.in (fresh)",
                    "commodity": commodity,
                    "state": state,
                    "fetched_at": now.isoformat(),
                    "records": records
                }
        except Exception as e:
            print(f"API fetch error: {e}")
    
    # Fallback to mock data if API fails or no API key
    records = get_mock_market_data(commodity, state)
    
    # Update cache with mock data
    MARKET_CACHE[cache_key] = {
        "updated_at": now,
        "records": records
    }
    
    return {
        "source": "mock data (demo mode)",
        "commodity": commodity,
        "state": state,
        "fetched_at": now.isoformat(),
        "records": records,
        "note": "Connect DATA_GOV_API_KEY for real market data"
    }

@app.get("/alerts")
async def get_alerts(phone: str):
    notifications = NOTIFICATIONS_DB.get(phone, [])
    unread_count = sum(1 for n in notifications if not n.get("read"))
    return {"notifications": notifications, "unread": unread_count}

class MarkReadReq(BaseModel):
    ids: Optional[list] = None

@app.post("/alerts/read")
async def mark_alerts_read(phone: str, body: MarkReadReq):
    notifications = NOTIFICATIONS_DB.get(phone, [])
    ids = body.ids or []
    if not ids:
        for n in notifications:
            n["read"] = True
    else:
        for n in notifications:
            if n.get("id") in ids:
                n["read"] = True
    return {"success": True, "updated": len(ids) if ids else len(notifications)}

@app.delete("/alerts/{notification_id}")
async def delete_alert(phone: str, notification_id: str):
    notifications = NOTIFICATIONS_DB.get(phone, [])
    before = len(notifications)
    NOTIFICATIONS_DB[phone] = [n for n in notifications if n.get("id") != notification_id]
    return {"success": True, "deleted": 1 if len(NOTIFICATIONS_DB.get(phone, [])) < before else 0}

@app.get("/schemes")
async def get_schemes(summarize: bool = True, lang: Optional[str] = "en"):
    global SCHEMES_CACHE
    now = datetime.utcnow()
    
    needs_refresh = (
        not SCHEMES_CACHE.get("summary") or 
        not SCHEMES_CACHE.get("updated_at") or
        (now - SCHEMES_CACHE["updated_at"]) > timedelta(hours=6) or
        SCHEMES_CACHE.get("lang") != lang
    )
    
    if needs_refresh:
        try:
            lang_names = {
                "hi": "Hindi (हिंदी)", "ta": "Tamil (தமிழ்)", "te": "Telugu (తెలుగు)",
                "kn": "Kannada (ಕನ್ನಡ)", "ml": "Malayalam (മലയാളം)", "bn": "Bengali (বাংলা)",
                "mr": "Marathi (मराठी)", "gu": "Gujarati (ગુજરાતી)", "pa": "Punjabi (ਪੰਜਾਬੀ)",
                "en": "English"
            }
            
            lang_name = lang_names.get(lang, "English")
            
            prompt = (
                f"You are an agricultural policy expert in India. Respond in {lang_name} language.\n\n"
                "Summarize major Indian government schemes for farmers:\n"
                "1. PM-KISAN (Direct income support)\n"
                "2. Pradhan Mantri Fasal Bima Yojana (Crop Insurance)\n"
                "3. Kisan Credit Card (KCC)\n"
                "4. Soil Health Card Scheme\n"
                "5. PM-KUSUM (Solar pump subsidy)\n"
                "6. e-NAM (National Agriculture Market)\n"
                "7. Organic farming schemes\n\n"
                "For each: Name, Eligibility (1 line), Benefit (1 line), How to Apply (1-2 lines).\n"
                "Keep simple for farmers. Include: pmkisan.gov.in, agricoop.nic.in"
            )
            
            summary = call_gemini_text(prompt)
            
            SCHEMES_CACHE = {
                "updated_at": now,
                "summary": summary,
                "lang": lang,
                "raw": {"sources": ["https://pmkisan.gov.in", "https://agricoop.nic.in", "https://farmer.gov.in"]}
            }
            
        except HTTPException:
            raise
        except Exception as e:
            traceback.print_exc()
            if not SCHEMES_CACHE.get("summary"):
                raise HTTPException(status_code=500, detail=f"Failed to fetch schemes: {str(e)}")
    
    if not summarize:
        return SCHEMES_CACHE
    
    return {
        "summary": SCHEMES_CACHE["summary"],
        "language": lang,
        "cached_at": SCHEMES_CACHE["updated_at"].isoformat() if SCHEMES_CACHE.get("updated_at") else None
    }

# ---------- BACKGROUND SCHEDULER ----------
scheduler = AsyncIOScheduler()

def refresh_market_cache_job():
    if not DATA_GOV_API_KEY:
        return
        
    try:
        for commodity in ["wheat", "rice", "maize"]:
            url = f"{DATA_GOV_BASE}/{DATA_GOV_RESOURCE_ID}"
            params = {"api-key": DATA_GOV_API_KEY, "format": "json", "limit": 50, "filters[commodity]": commodity}
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                print(f"[scheduler] Refreshed market data for {commodity}")
    except Exception as e:
        print(f"[scheduler] Market refresh error: {e}")

def refresh_schemes_cache_job():
    # Don't auto-refresh to save API quota
    pass

def check_price_alerts_job():
    try:
        # Group alerts by (commodity, state) to minimize calls
        grouped = {}
        for alert in PRICE_ALERTS_DB.values():
            if not alert.get("active"):
                continue
            key = (alert.get("commodity"), alert.get("state"))
            grouped.setdefault(key, []).append(alert)

        for (commodity, state), alerts in grouped.items():
            try:
                # Query own endpoint to reuse logic and caching
                params = {"commodity": commodity or "wheat"}
                if state:
                    params["state"] = state
                # Direct function call instead of HTTP
                data = None
                try:
                    # Use real/mocked data via helper
                    records = get_mock_market_data(commodity or "wheat", state)
                    data = {"records": records}
                except Exception:
                    data = None

                if not data or not data.get("records"):
                    continue
                # Use the first record's modal as current price (demo simplification)
                latest = data["records"][0]
                try:
                    latest_price = float(latest.get("modal_price") or latest.get("max_price") or latest.get("min_price") or 0)
                except Exception:
                    latest_price = 0

                for a in alerts:
                    if evaluate_alert_condition(a, latest_price):
                        title = f"Price alert: {a['commodity'].capitalize()}"
                        direction = "≥" if a["alert_type"] == "above" else "≤"
                        msg = (
                            f"{a['commodity'].capitalize()} price {direction} ₹{a['threshold']}"
                            f" (current: ₹{int(latest_price)})"
                        )
                        add_notification(a["phone"], title, msg, {
                            "commodity": a["commodity"],
                            "state": a.get("state"),
                            "threshold": a["threshold"],
                            "alert_type": a["alert_type"],
                            "matched_at": datetime.utcnow().isoformat()
                        })
                        # Optional: deactivate one-time alerts
                        a["active"] = False
            except Exception as inner_e:
                print(f"[alerts] Check error for {(commodity, state)}: {inner_e}")
    except Exception as e:
        print(f"[alerts] Background check error: {e}")

scheduler.add_job(refresh_market_cache_job, "interval", hours=6, id="market_refresh")
scheduler.add_job(check_price_alerts_job, "interval", minutes=2, id="alerts_check")

@app.on_event("startup")
async def startup_event():
    """Start scheduler on app startup"""
    scheduler.start()
    print("=" * 60)
    print("🌾 KisanAI Backend is running!")
    print("=" * 60)
    print(f"📍 API Base: http://localhost:8000")
    print(f"📖 Docs: http://localhost:8000/docs")
    print(f"🔑 Data.gov.in API: {'✅ Connected' if DATA_GOV_API_KEY else '⚠️  Mock Mode'}")
    print(f"🌐 Supported Languages: en, hi, ta, te, kn, ml, bn, mr, gu, pa, or, as, ur")
    print("=" * 60)

@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown scheduler gracefully"""
    scheduler.shutdown()
    print("Background scheduler stopped")

# ========== USER PREFERENCES ENDPOINT ==========

@app.get("/api/user")
async def get_user_preferences(phone: str = "guest"):
    """
    Get user preferences and profile information.
    This is a simplified version - in a real app, you would get this from a database.
    """
    # Default values for guest user
    user_data = {
        "user": {
            "name": "Guest User",
            "phone": "guest",
            "is_guest": True
        },
        "ui_language": "en",
        "voice_code": "en-US",
        "preferred_language": "en"
    }
    
    # If not guest, try to get user data from USERS_DB
    if phone != "guest" and phone in USERS_DB:
        user = USERS_DB[phone]
        user_data["user"] = {
            "name": user.get("name", "User"),
            "phone": phone,
            "state": user.get("state"),
            "district": user.get("district"),
            "is_guest": False
        }
        user_data["ui_language"] = user.get("ui_language", "en")
        user_data["voice_code"] = user.get("voice_code", "en-US")
        user_data["preferred_language"] = user.get("preferred_language", "en")
    
    return JSONResponse(content=user_data)

# ========== WEATHER ENDPOINT ==========

@app.get("/weather")
async def get_weather(city: str = "Hyderabad"):
    """
    Get weather data for a specific city.
    For now, returns mock data. In a real application, you would connect to a weather API.
    """
    try:
        # Mock weather data - replace with actual API call in production
        weather_data = {
            "location": {
                "city": city,
                "country": "India"
            },
            "current": {
                "temp_c": 28.5,
                "condition": {
                    "text": "Partly cloudy",
                    "icon": "//cdn.weatherapi.com/weather/64x64/day/116.png"
                },
                "wind_kph": 12.3,
                "wind_gust_kph": 18.5,
                "humidity": 65,
                "precip_mm": 0.1,
                "feelslike_c": 30.2,
                "uv": 6.0,
                "air_quality": {
                    "us-epa-index": 2,
                    "gb-defra-index": 4
                }
            },
            "forecast": {
                "forecastday": [
                    {
                        "date": "2023-06-15",
                        "day": {
                            "maxtemp_c": 32.0,
                            "mintemp_c": 25.0,
                            "avgtemp_c": 28.5,
                            "maxwind_kph": 15.0,
                            "totalprecip_mm": 0.2,
                            "avghumidity": 68,
                            "condition": {
                                "text": "Partly cloudy",
                                "icon": "//cdn.weatherapi.com/weather/64x64/day/116.png"
                            },
                            "uv": 6.0
                        },
                        "hour": [
                            {
                                "time": "00:00",
                                "temp_c": 26.0,
                                "condition": {
                                    "text": "Clear",
                                    "icon": "//cdn.weatherapi.com/weather/64x64/night/113.png"
                                }
                            },
                            # Add more hourly data as needed
                        ]
                    }
                ]
            }
        }
        
        return JSONResponse(content=weather_data)
    except Exception as e:
        print(f"Error getting weather data: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch weather data")

# ========== ID VERIFICATION ENDPOINTS ==========
# ============== ID VERIFICATION UTILITIES ==============

def extract_text_from_document(file_path: str, doc_type: DocumentType) -> dict:
    """Mock implementation - replace with actual document processing"""
    if doc_type == DocumentType.AADHAAR:
        return {"name": "Test User", "age": "30", "state": "Karnataka"}
    elif doc_type == DocumentType.LAND_RECORD:
        return {"farmer": "true", "land_size": "1.5", "state": "Karnataka"}
    elif doc_type == DocumentType.RATION_CARD:
        return {"income_group": "BPL"}
    elif doc_type == DocumentType.CASTE_CERTIFICATE:
        return {"category": "SC"}
    return {}

def determine_eligible_schemes(profile: UserProfile) -> tuple[list[str], list[str]]:
    """Determine eligible schemes based on user profile data"""
    eligible = []
    missing = []
    
    if profile.is_farmer and profile.land_size and profile.land_size <= 2:
        eligible.append("PM-KISAN")
    else:
        if not profile.is_farmer:
            missing.append("land_record")
    
    if profile.income_group and profile.income_group in ["BPL", "EWS"]:
        eligible.append("Seed & Fertilizer Subsidy")
    elif not profile.income_group:
        missing.append("ration_card")
    
    if profile.category and profile.category in ["SC", "ST"]:
        eligible.append("SC/ST Farmer Grant")
    elif not profile.category:
        missing.append("caste_certificate")
    
    if profile.state == "Tamil Nadu":
        eligible.append("Tamil Nadu Free Crop Insurance")
    
    return eligible, missing

@app.post("/verify-id")
async def verify_id(
    file: UploadFile = File(...),
    document_type: str = Form(...),
    phone: str = Form(...)
):
    try:
        # Validate document type
        try:
            doc_type = DocumentType(document_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid document type. Must be one of: {[t.value for t in DocumentType]}"
            )
        
        # Save uploaded file
        file_path = await save_upload_file(file)
        
        # Extract data from document
        extracted_data = extract_text_from_document(file_path, doc_type)
        
        # Get or create user profile
        if phone not in user_profiles:
            user_profiles[phone] = UserProfile()
        
        # Update profile with extracted data
        profile = user_profiles[phone]
        
        if doc_type == DocumentType.AADHAAR:
            profile.name = extracted_data.get("name")
            if "age" in extracted_data:
                profile.age = int(extracted_data["age"])
            profile.state = extracted_data.get("state")
        elif doc_type == DocumentType.LAND_RECORD:
            profile.is_farmer = extracted_data.get("farmer", "").lower() == "true"
            if "land_size" in extracted_data:
                profile.land_size = float(extracted_data["land_size"])
            if "state" in extracted_data:
                profile.state = extracted_data["state"]
        elif doc_type == DocumentType.RATION_CARD:
            profile.income_group = extracted_data.get("income_group")
        elif doc_type == DocumentType.CASTE_CERTIFICATE:
            profile.category = extracted_data.get("category")
        
        profile.documents_uploaded[doc_type] = True
        profile.last_updated = datetime.utcnow()
        
        # Determine eligible schemes
        eligible_schemes, missing_fields = determine_eligible_schemes(profile)
        
        # Prepare response
        response_data = {
            "status": "success",
            "extracted_data": {
                "name": profile.name,
                "age": profile.age,
                "state": profile.state,
                "category": profile.category,
                "is_farmer": profile.is_farmer,
                "land_size": profile.land_size,
                "income_group": profile.income_group
            },
            "eligible_schemes": eligible_schemes,
            "missing_fields": missing_fields
        }
        
        return response_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def save_upload_file(upload_file: UploadFile, destination: str = "uploads") -> str:
    """Save uploaded file to the specified directory and return the file path."""
    try:
        os.makedirs(destination, exist_ok=True)
        file_path = os.path.join(destination, upload_file.filename)
        
        # Handle filename conflicts
        counter = 1
        name, ext = os.path.splitext(upload_file.filename)
        while os.path.exists(file_path):
            file_path = os.path.join(destination, f"{name}_{counter}{ext}")
            counter += 1
        
        # Save the file
        with open(file_path, "wb") as buffer:
            content = await upload_file.read()
            buffer.write(content)
        
        return file_path
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("farmer_agent_app:app", host="0.0.0.0", port=8000, reload=True)