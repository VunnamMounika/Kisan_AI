from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
import requests
import os
from datetime import datetime, timedelta
import secrets
import json
from pathlib import Path
import hashlib

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

API_BASE = "http://localhost:8000"

# JSON Database file
DB_FILE = "users_db.json"

# Initialize database if it doesn't exist
def init_db():
    if not Path(DB_FILE).exists():
        with open(DB_FILE, 'w') as f:
            json.dump({"users": []}, f)

def load_db():
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except:
        return {"users": []}

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def find_user(phone):
    """Find user by phone number"""
    db = load_db()
    for user in db['users']:
        if user['phone'] == phone:
            return user
    return None

def create_user(name, phone, state, district, password):
    """Create new user in database"""
    db = load_db()
    
    # Check if user already exists
    if find_user(phone):
        return None
    
    user = {
        "id": f"user_{len(db['users']) + 1}",
        "name": name,
        "phone": phone,
        "state": state,
        "district": district,
        "password": hash_password(password),
        "created_at": datetime.now().isoformat()
    }
    
    db['users'].append(user)
    save_db(db)
    return user

# EXPANDED LANGUAGE MAP with language codes for translation
LANGUAGE_MAP = {
    "auto": "Auto-detect",
    "en": "English",
    "hi": "Hindi (हिंदी)",
    "ta": "Tamil (தமிழ்)",
    "te": "Telugu (తెలుగు)",
    "kn": "Kannada (ಕನ್ನಡ)",
    "ml": "Malayalam (മലയാളം)",
    "bn": "Bengali (বাংলা)",
    "mr": "Marathi (मराठी)",
    "gu": "Gujarati (ગુજરાતી)",
    "pa": "Punjabi (ਪੰਜਾਬੀ)",
    "or": "Odia (ଓଡ଼ିଆ)",
    "as": "Assamese (অসমীয়া)",
    "ur": "Urdu (اردو)",
    "sa": "Sanskrit (संस्कृत)",
    "ne": "Nepali (नेपाली)",
    "sd": "Sindhi (سنڌي)",
    "ks": "Kashmiri (कॉशुर)",
    "mai": "Maithili (मैथिली)",
    "sat": "Santali (ᱥᱟᱱᱛᱟᱲᱤ)",
    "doi": "Dogri (डोगरी)",
    "mni": "Manipuri (মৈতৈলোন্)",
    "kok": "Konkani (कोंकणी)",
    "es": "Spanish (Español)",
    "fr": "French (Français)",
    "de": "German (Deutsch)",
    "zh": "Chinese (中文)",
    "ar": "Arabic (العربية)",
    "ru": "Russian (Русский)",
    "pt": "Portuguese (Português)",
    "ja": "Japanese (日本語)",
    "ko": "Korean (한국어)",
    "it": "Italian (Italiano)",
    "tr": "Turkish (Türkçe)",
    "vi": "Vietnamese (Tiếng Việt)",
    "th": "Thai (ไทย)",
    "id": "Indonesian (Bahasa Indonesia)",
    "ms": "Malay (Bahasa Melayu)",
    "fil": "Filipino (Tagalog)",
    "sw": "Swahili (Kiswahili)"
}

# Voice language codes mapping (for Web Speech API)
VOICE_LANGUAGE_CODES = {
    "en": "en-US",
    "hi": "hi-IN",
    "ta": "ta-IN",
    "te": "te-IN",
    "kn": "kn-IN",
    "ml": "ml-IN",
    "bn": "bn-IN",
    "mr": "mr-IN",
    "gu": "gu-IN",
    "pa": "pa-IN",
    "or": "or-IN",
    "as": "as-IN",
    "ur": "ur-PK",
    "ne": "ne-NP",
    "es": "es-ES",
    "fr": "fr-FR",
    "de": "de-DE",
    "zh": "zh-CN",
    "ar": "ar-SA",
    "ru": "ru-RU",
    "pt": "pt-BR",
    "ja": "ja-JP",
    "ko": "ko-KR",
    "it": "it-IT",
    "tr": "tr-TR",
    "vi": "vi-VN",
    "th": "th-TH",
    "id": "id-ID",
    "ms": "ms-MY",
    "fil": "fil-PH"
}

# UI Translation dictionary
UI_TRANSLATIONS = {
    "en": {
        "dashboard": "Dashboard",
        "chat": "Chat Assistant",
        "diagnose": "Crop Diagnosis",
        "market": "Market Prices",
        "schemes": "Government Schemes",
        "settings": "Settings",
        "logout": "Logout",
        "welcome": "Welcome",
        "select_language": "Select Language",
        "webpage_language": "Webpage Language",
        "content_language": "Content Language",
        "voice_assistant": "Voice Assistant",
        "speak": "Speak",
        "listening": "Listening...",
        "stop": "Stop",
        "type_message": "Type your message...",
        "send": "Send",
        "upload_image": "Upload Image",
        "diagnose_crop": "Diagnose Crop",
        "commodity": "Commodity",
        "state": "State",
        "search_prices": "Search Prices",
        "loading": "Loading...",
        "error": "Error",
        "success": "Success"
    },
    "hi": {
        "dashboard": "डैशबोर्ड",
        "chat": "चैट सहायक",
        "diagnose": "फसल निदान",
        "market": "बाजार मूल्य",
        "schemes": "सरकारी योजनाएं",
        "settings": "सेटिंग्स",
        "logout": "लॉगआउट",
        "welcome": "स्वागत है",
        "select_language": "भाषा चुनें",
        "webpage_language": "वेबपेज भाषा",
        "content_language": "सामग्री भाषा",
        "voice_assistant": "आवाज सहायक",
        "speak": "बोलें",
        "listening": "सुन रहा है...",
        "stop": "रुकें",
        "type_message": "अपना संदेश टाइप करें...",
        "send": "भेजें",
        "upload_image": "छवि अपलोड करें",
        "diagnose_crop": "फसल का निदान करें",
        "commodity": "वस्तु",
        "state": "राज्य",
        "search_prices": "मूल्य खोजें",
        "loading": "लोड हो रहा है...",
        "error": "त्रुटि",
        "success": "सफलता"
    },
    "ta": {
        "dashboard": "முகப்பு",
        "chat": "அரட்டை உதவியாளர்",
        "diagnose": "பயிர் கண்டறிதல்",
        "market": "சந்தை விலைகள்",
        "schemes": "அரசு திட்டங்கள்",
        "settings": "அமைப்புகள்",
        "logout": "வெளியேறு",
        "welcome": "வரவேற்கிறோம்",
        "select_language": "மொழியைத் தேர்ந்தெடுக்கவும்",
        "webpage_language": "இணையப்பக்க மொழி",
        "content_language": "உள்ளடக்க மொழி",
        "voice_assistant": "குரல் உதவியாளர்",
        "speak": "பேசு",
        "listening": "கேட்கிறது...",
        "stop": "நிறுத்து",
        "type_message": "உங்கள் செய்தியை தட்டச்சு செய்யவும்...",
        "send": "அனுப்பு",
        "upload_image": "படத்தை பதிவேற்றவும்",
        "diagnose_crop": "பயிரைக் கண்டறியவும்",
        "commodity": "பொருள்",
        "state": "மாநிலம்",
        "search_prices": "விலைகளைத் தேடு",
        "loading": "ஏற்றுகிறது...",
        "error": "பிழை",
        "success": "வெற்றி"
    },
    "te": {
        "dashboard": "డాష్‌బోర్డ్",
        "chat": "చాట్ సహాయకుడు",
        "diagnose": "పంట నిర్ధారణ",
        "market": "మార్కెట్ ధరలు",
        "schemes": "ప్రభుత్వ పథకాలు",
        "settings": "సెట్టింగ్‌లు",
        "logout": "లాగౌట్",
        "welcome": "స్వాగతం",
        "select_language": "భాషను ఎంచుకోండి",
        "webpage_language": "వెబ్‌పేజీ భాష",
        "content_language": "కంటెంట్ భాష",
        "voice_assistant": "వాయిస్ అసిస్టెంట్",
        "speak": "మాట్లాడండి",
        "listening": "వింటోంది...",
        "stop": "ఆపు",
        "type_message": "మీ సందేశాన్ని టైప్ చేయండి...",
        "send": "పంపు",
        "upload_image": "చిత్రాన్ని అప్‌లోడ్ చేయండి",
        "diagnose_crop": "పంటను నిర్ధారించండి",
        "commodity": "వస్తువు",
        "state": "రాష్ట్రం",
        "search_prices": "ధరలను శోధించండి",
        "loading": "లోడ్ అవుతోంది...",
        "error": "లోపం",
        "success": "విజయం"
    },
    "bn": {
        "dashboard": "ড্যাশবোর্ড",
        "chat": "চ্যাট সহায়ক",
        "diagnose": "ফসল নির্ণয়",
        "market": "বাজার মূল্য",
        "schemes": "সরকারি প্রকল্প",
        "settings": "সেটিংস",
        "logout": "লগআউট",
        "welcome": "স্বাগতম",
        "select_language": "ভাষা নির্বাচন করুন",
        "webpage_language": "ওয়েবপেজ ভাষা",
        "content_language": "বিষয়বস্তু ভাষা",
        "voice_assistant": "ভয়েস সহায়ক",
        "speak": "বলুন",
        "listening": "শুনছে...",
        "stop": "থামুন",
        "type_message": "আপনার বার্তা টাইপ করুন...",
        "send": "পাঠান",
        "upload_image": "ছবি আপলোড করুন",
        "diagnose_crop": "ফসল নির্ণয় করুন",
        "commodity": "পণ্য",
        "state": "রাজ্য",
        "search_prices": "দাম অনুসন্ধান করুন",
        "loading": "লোড হচ্ছে...",
        "error": "ত্রুটি",
        "success": "সফলতা"
    }
}

# Helper functions
def post_json(path, payload, timeout=60):
    try:
        response = requests.post(API_BASE + path, json=payload, timeout=timeout)
        return response
    except Exception as e:
        print(f"API Error: {e}")
        return None

def post_file(path, files=None, data=None, timeout=120):
    try:
        response = requests.post(API_BASE + path, files=files, data=data, timeout=timeout)
        return response
    except Exception as e:
        print(f"API Error: {e}")
        return None

def get_json(path, params=None, timeout=60):
    try:
        response = requests.get(API_BASE + path, params=params, timeout=timeout)
        return response
    except Exception as e:
        print(f"API Error: {e}")
        return None

# Decorator for login required
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_data' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Auth routes
@app.route('/')
def index():
    if 'user_data' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        phone = data.get('phone')
        password = data.get('password')
        
        if phone and password:
            # Check in JSON database
            user = find_user(phone)
            
            if user and user['password'] == hash_password(password):
                # Remove password from session data
                user_data = {k: v for k, v in user.items() if k != 'password'}
                session['user_data'] = user_data
                session['preferred_language'] = 'en'
                session['ui_language'] = 'en'  # For webpage translation
                session['notifications'] = []
                return jsonify({"success": True, "redirect": url_for('dashboard')})
            else:
                return jsonify({"success": False, "error": "Invalid phone number or password"}), 401
        return jsonify({"success": False, "error": "Missing credentials"}), 400
    
    return render_template('login.html')

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    if not all([data.get('name'), data.get('phone'), data.get('state'), 
                data.get('district'), data.get('password')]):
        return jsonify({"success": False, "error": "Missing fields"}), 400
    
    if data.get('password') != data.get('confirm_password'):
        return jsonify({"success": False, "error": "Passwords don't match"}), 400
    
    if len(data.get('password', '')) < 6:
        return jsonify({"success": False, "error": "Password too short (minimum 6 characters)"}), 400
    
    # Create user in JSON database
    user = create_user(
        name=data.get('name'),
        phone=data.get('phone'),
        state=data.get('state'),
        district=data.get('district'),
        password=data.get('password')
    )
    
    if user:
        return jsonify({"success": True, "message": "Account created successfully! Please login."})
    else:
        return jsonify({"success": False, "error": "User with this phone number already exists"}), 400

@app.route('/guest-login', methods=['POST'])
def guest_login():
    session['user_data'] = {"name": "Guest", "phone": "guest", "id": "guest"}
    session['preferred_language'] = 'en'
    session['ui_language'] = 'en'
    session['notifications'] = []
    return jsonify({"success": True, "redirect": url_for('dashboard')})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Main app routes
@app.route('/dashboard')
@login_required
def dashboard():
    user = session.get('user_data', {})
    lang = session.get('preferred_language', 'en')
    ui_lang = session.get('ui_language', 'en')
    
    # Get UI translations for the selected language
    translations = UI_TRANSLATIONS.get(ui_lang, UI_TRANSLATIONS['en'])
    voice_code = VOICE_LANGUAGE_CODES.get(lang, 'en-US')
    
    return render_template('dashboard.html', 
                         user=user, 
                         lang=lang, 
                         ui_lang=ui_lang, 
                         language_map=LANGUAGE_MAP,
                         translations=translations,
                         voice_code=voice_code)

@app.route('/api/chat', methods=['POST'])
@login_required
def chat():
    data = request.get_json()
    text = data.get('text')
    lang = data.get('lang') or session.get('preferred_language', 'en')
    
    if not text:
        return jsonify({"error": "Text required"}), 400
    
    payload = {"text": text}
    # Only send language if it's not 'auto'
    if lang and lang != 'auto':
        payload["lang"] = lang
    
    r = post_json("/chat", payload)
    
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        error_detail = r.json().get("detail", "Failed to get response") if r else "Server connection error. Please ensure backend is running on port 8000."
        return jsonify({"error": error_detail}), 500

@app.route('/api/diagnose', methods=['POST'])
@login_required
def diagnose():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    crop = request.form.get('crop', '')
    lang = request.form.get('lang') or session.get('preferred_language', 'en')
    
    # Read file content
    file_content = file.read()
    file.seek(0)  # Reset file pointer
    
    files = {'file': (file.filename, file_content, file.content_type or 'image/jpeg')}
    data = {'crop': crop, 'lang': lang if lang != 'auto' else 'en'}
    
    r = post_file("/diagnose-image", files=files, data=data)
    
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        error_detail = r.json().get("detail", "Diagnosis failed") if r else "Server connection error. Please ensure backend is running on port 8000."
        return jsonify({"error": error_detail}), 500

@app.route('/api/market-prices', methods=['GET'])
@login_required
def market_prices():
    commodity = request.args.get('commodity')
    state = request.args.get('state')
    mandi = request.args.get('mandi')
    
    if not commodity:
        return jsonify({"error": "Commodity required"}), 400
    
    params = {"commodity": commodity}
    if state:
        params["state"] = state
    if mandi:
        params["mandi"] = mandi
    
    r = get_json("/market-prices", params=params)
    
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        error_detail = r.json().get("detail", "Failed to fetch prices") if r else "Server connection error. Please ensure backend is running on port 8000."
        return jsonify({"error": error_detail}), 500

@app.route('/api/price-alerts', methods=['POST'])
@login_required
def price_alerts():
    if session['user_data'].get('phone') == 'guest':
        return jsonify({"error": "Guest users cannot create alerts"}), 403
    
    data = request.get_json()
    payload = {
        "phone": session['user_data'].get('phone'),
        "commodity": data.get('commodity'),
        "state": data.get('state'),
        "threshold": data.get('threshold'),
        "alert_type": data.get('alert_type')
    }
    
    r = post_json("/price-alerts", payload)
    
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        error_detail = r.json().get("detail", "Failed to create alert") if r else "Server connection error"
        return jsonify({"error": error_detail}), 500

@app.route('/api/schemes', methods=['GET'])
@login_required
def schemes():
    # Get language from query param or session
    lang = request.args.get('lang') or session.get('preferred_language', 'en')
    
    # Don't send 'auto' to backend
    if lang == 'auto':
        lang = 'en'
    
    r = get_json("/schemes", params={"summarize": "true", "lang": lang})
    
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        error_detail = r.json().get("detail", "Failed to fetch schemes") if r else "Server connection error. Please ensure backend is running on port 8000."
        return jsonify({"error": error_detail}), 500

@app.route('/api/scheme-notifications', methods=['POST'])
@login_required
def scheme_notifications():
    if session['user_data'].get('phone') == 'guest':
        return jsonify({"error": "Guest users cannot subscribe"}), 403
    
    data = request.get_json()
    payload = {
        "phone": session['user_data'].get('phone'),
        "categories": data.get('categories', []),
        "frequency": data.get('frequency', 'weekly')
    }
    
    r = post_json("/scheme-notifications", payload)
    
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        error_detail = r.json().get("detail", "Subscription failed") if r else "Server connection error"
        return jsonify({"error": error_detail}), 500

@app.route('/api/subscribe', methods=['POST'])
@login_required
def subscribe():
    data = request.get_json()
    phone = data.get('phone') or session['user_data'].get('phone')
    commodity = data.get('commodity')
    
    if not phone or not commodity:
        return jsonify({"error": "Missing fields"}), 400
    
    payload = {"phone": phone, "commodity": commodity}
    r = post_json("/subscribe", payload)
    
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        error_detail = r.json().get("detail", "Subscription failed") if r else "Server connection error"
        return jsonify({"error": error_detail}), 500

@app.route('/api/language', methods=['POST'])
@login_required
def set_language():
    data = request.get_json()
    lang = data.get('language', 'en')
    session['preferred_language'] = lang
    session.modified = True
    return jsonify({"success": True, "language": lang})

@app.route('/api/ui-language', methods=['POST'])
@login_required
def set_ui_language():
    """Set UI/webpage translation language"""
    data = request.get_json()
    lang = data.get('language', 'en')
    session['ui_language'] = lang
    session.modified = True
    
    # Get translations for the new language
    translations = UI_TRANSLATIONS.get(lang, UI_TRANSLATIONS['en'])
    
    return jsonify({
        "success": True, 
        "ui_language": lang,
        "translations": translations
    })

@app.route('/api/translations/<lang>')
def get_translations(lang):
    """Get UI translations for a specific language"""
    translations = UI_TRANSLATIONS.get(lang, UI_TRANSLATIONS['en'])
    return jsonify(translations)

@app.route('/api/user')
@login_required
def get_user():
    user = session.get('user_data', {})
    lang = session.get('preferred_language', 'en')
    ui_lang = session.get('ui_language', 'en')
    
    return jsonify({
        "user": user,
        "preferred_language": lang,
        "ui_language": ui_lang,
        "language_name": LANGUAGE_MAP.get(lang, "English"),
        "ui_language_name": LANGUAGE_MAP.get(ui_lang, "English"),
        "voice_code": VOICE_LANGUAGE_CODES.get(lang, 'en-US'),
        "translations": UI_TRANSLATIONS.get(ui_lang, UI_TRANSLATIONS['en'])
    })

@app.route('/api/languages')
def get_languages():
    """Get list of supported languages"""
    return jsonify({
        "languages": LANGUAGE_MAP,
        "voice_codes": VOICE_LANGUAGE_CODES,
        "count": len(LANGUAGE_MAP)
    })

@app.route('/api/voice-to-text', methods=['POST'])
@login_required
def voice_to_text():
    """Process voice input (placeholder - actual processing done in frontend)"""
    data = request.get_json()
    text = data.get('text')
    lang = data.get('lang') or session.get('preferred_language', 'en')
    
    if not text:
        return jsonify({"error": "No text provided"}), 400
    
    return jsonify({
        "success": True,
        "text": text,
        "language": lang
    })

@app.route('/api/alerts', methods=['GET'])
@login_required
def get_alerts_proxy():
    phone = session.get('user_data', {}).get('phone')
    if not phone or phone == 'guest':
        return jsonify({"notifications": [], "unread": 0})
    r = get_json('/alerts', params={"phone": phone})
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        return jsonify({"notifications": [], "unread": 0}), 200

@app.route('/api/alerts/read', methods=['POST'])
@login_required
def mark_alerts_read_proxy():
    phone = session.get('user_data', {}).get('phone')
    if not phone or phone == 'guest':
        return jsonify({"success": True, "updated": 0})
    data = request.get_json() or {}
    r = requests.post(API_BASE + '/alerts/read', params={"phone": phone}, json=data, timeout=30)
    if r and r.status_code == 200:
        return jsonify(r.json())
    else:
        return jsonify({"success": False, "updated": 0}), 200

@app.route('/api/alerts/<notification_id>', methods=['DELETE'])
@login_required
def delete_alert_proxy(notification_id):
    phone = session.get('user_data', {}).get('phone')
    if not phone or phone == 'guest':
        return jsonify({"success": False, "deleted": 0}), 200
    try:
        r = requests.delete(API_BASE + f'/alerts/{notification_id}', params={"phone": phone}, timeout=30)
        if r and r.status_code == 200:
            return jsonify(r.json())
    except Exception:
        pass
    return jsonify({"success": False, "deleted": 0}), 200

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    print("=" * 60)
    print("🌾 KisanAI Frontend is running!")
    print("=" * 60)
    print(f"📍 Access at: http://localhost:5000")
    print(f"🔗 Backend API: {API_BASE}")
    print(f"💾 User Database: {DB_FILE}")
    print(f"🌐 Supported Languages: {len(LANGUAGE_MAP)}")
    print(f"🎤 Voice Assistant: Enabled")
    print(f"🌍 UI Translation: Enabled")
    print(f"   Languages: {', '.join([k for k in LANGUAGE_MAP.keys() if k != 'auto'])}")
    print("=" * 60)
    app.run(debug=True, port=5000)