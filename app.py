from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
import requests
import os
from datetime import datetime, timedelta
import secrets

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

API_BASE = "http://localhost:8000"

# EXPANDED LANGUAGE MAP - Added Telugu, Marathi, Malayalam and more
LANGUAGE_MAP = {
    "auto": "Auto-detect",
    "en": "English",
    "hi": "Hindi (हिंदी)",
    "ta": "Tamil (தமிழ்)",
    "te": "Telugu (తెలుగు)",  # ADDED
    "kn": "Kannada (ಕನ್ನಡ)",
    "ml": "Malayalam (മലയാളം)",  # ADDED
    "bn": "Bengali (বাংলা)",
    "mr": "Marathi (मराठी)",  # ADDED
    "gu": "Gujarati (ગુજરાતી)",
    "pa": "Punjabi (ਪੰਜਾਬੀ)",
    "or": "Odia (ଓଡ଼ିଆ)",
    "as": "Assamese (অসমীয়া)",
    "ur": "Urdu (اردو)",
    "sa": "Sanskrit (संस्कृत)",  # ADDED
    "ne": "Nepali (नेपाली)",  # ADDED
    "sd": "Sindhi (سنڌي)"  # ADDED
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
            payload = {"phone": phone, "password": password}
            r = post_json("/auth/login", payload)
            
            if r and r.status_code == 200:
                user_data = r.json().get("user", {})
                session['user_data'] = user_data
                session['preferred_language'] = 'en'  # Default to English instead of auto
                session['notifications'] = []
                return jsonify({"success": True, "redirect": url_for('dashboard')})
            else:
                error = r.json().get("detail", "Login failed") if r else "Cannot connect to server"
                return jsonify({"success": False, "error": error}), 401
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
        return jsonify({"success": False, "error": "Password too short"}), 400
    
    payload = {
        "name": data.get('name'),
        "phone": data.get('phone'),
        "state": data.get('state'),
        "district": data.get('district'),
        "password": data.get('password')
    }
    
    r = post_json("/auth/signup", payload)
    
    if r and r.status_code == 200:
        return jsonify({"success": True, "message": "Account created! Please login."})
    else:
        error = r.json().get("detail", "Signup failed") if r else "Server error"
        return jsonify({"success": False, "error": error}), 400

@app.route('/guest-login', methods=['POST'])
def guest_login():
    session['user_data'] = {"name": "Guest", "phone": "guest", "id": "guest"}
    session['preferred_language'] = 'en'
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
    return render_template('dashboard.html', user=user, lang=lang, language_map=LANGUAGE_MAP)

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

@app.route('/api/user')
@login_required
def get_user():
    user = session.get('user_data', {})
    lang = session.get('preferred_language', 'en')
    return jsonify({
        "user": user,
        "preferred_language": lang,
        "language_name": LANGUAGE_MAP.get(lang, "English")
    })

@app.route('/api/languages')
def get_languages():
    """Get list of supported languages"""
    return jsonify({
        "languages": LANGUAGE_MAP,
        "count": len(LANGUAGE_MAP)
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🌾 KisanAI Frontend is running!")
    print("=" * 60)
    print(f"📍 Access at: http://localhost:5000")
    print(f"🔗 Backend API: {API_BASE}")
    print(f"🌐 Supported Languages: {len(LANGUAGE_MAP)}")
    print(f"   Languages: {', '.join([k for k in LANGUAGE_MAP.keys() if k != 'auto'])}")
    print("=" * 60)
    app.run(debug=True, port=5000)