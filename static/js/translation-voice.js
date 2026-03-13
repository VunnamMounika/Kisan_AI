// ============================================
// WEBPAGE TRANSLATION & VOICE ASSISTANT
// Add this to your dashboard.html <script> section
// ============================================

// Global variables
let currentUILang = 'en';
let currentVoiceLang = 'en-US';
let recognition = null;
let synthesis = window.speechSynthesis;
let isListening = false;

// ============================================
// 1. WEBPAGE TRANSLATION
// ============================================

function translatePage(targetLang) {
    fetch(`/api/translations/${targetLang}`)
        .then(response => response.json())
        .then(translations => {
            // Translate all elements with data-translate attribute
            document.querySelectorAll('[data-translate]').forEach(element => {
                const key = element.getAttribute('data-translate');
                if (translations[key]) {
                    if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
                        element.placeholder = translations[key];
                    } else {
                        element.textContent = translations[key];
                    }
                }
            });
            
            currentUILang = targetLang;
            console.log(`Page translated to ${targetLang}`);
        })
        .catch(error => {
            console.error('Translation error:', error);
            showNotification('Translation failed', 'error');
        });
}

function setUILanguage(lang) {
    fetch('/api/ui-language', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ language: lang })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            translatePage(lang);
            showNotification('Language updated successfully', 'success');
        }
    })
    .catch(error => {
        console.error('Error setting UI language:', error);
        showNotification('Failed to update language', 'error');
    });
}

// ============================================
// 2. VOICE ASSISTANT
// ============================================

function initVoiceAssistant() {
    // Check if browser supports Web Speech API
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        console.warn('Speech recognition not supported');
        showNotification('Voice assistant not supported in this browser', 'warning');
        return;
    }
    
    // Initialize speech recognition
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.lang = currentVoiceLang;
    
    // When speech is recognized
    recognition.onresult = function(event) {
        const transcript = event.results[0][0].transcript;
        console.log('Recognized:', transcript);
        
        // Put the text in the chat input
        const chatInput = document.querySelector('#chat-modal #chat-input');
        if (chatInput) {
            chatInput.value = transcript;
            chatInput.focus();
        } else {
            console.warn('Chat input textarea not found in modal');
        }
        
        stopListening();
        showNotification('Voice recognized: ' + transcript, 'success');
    };
    
    recognition.onerror = function(event) {
        console.error('Speech recognition error:', event.error);
        stopListening();
        
        let errorMessage = 'Voice recognition error';
        if (event.error === 'no-speech') {
            errorMessage = 'No speech detected';
        } else if (event.error === 'not-allowed') {
            errorMessage = 'Microphone access denied';
        }
        
        showNotification(errorMessage, 'error');
    };
    
    recognition.onend = function() {
        stopListening();
    };
}

function startListening() {
    if (!recognition) {
        initVoiceAssistant();
    }
    
    if (recognition && !isListening) {
        recognition.lang = currentVoiceLang;
        recognition.start();
        isListening = true;
        
        // Update UI
        const voiceBtn = document.getElementById('voiceBtn');
        const voiceStatus = document.getElementById('voiceStatus');
        
        if (voiceBtn) {
            voiceBtn.classList.add('listening');
            voiceBtn.innerHTML = '<i class="fas fa-stop"></i>';
        }
        
        if (voiceStatus) {
            voiceStatus.textContent = 'Listening...';
            voiceStatus.style.display = 'block';
        }
        
        console.log('Started listening...');
    }
}

function stopListening() {
    if (recognition && isListening) {
        recognition.stop();
        isListening = false;
        
        // Update UI
        const voiceBtn = document.getElementById('voiceBtn');
        const voiceStatus = document.getElementById('voiceStatus');
        
        if (voiceBtn) {
            voiceBtn.classList.remove('listening');
            voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        }
        
        if (voiceStatus) {
            voiceStatus.style.display = 'none';
        }
        
        console.log('Stopped listening');
    }
}

function toggleVoiceInput() {
    if (isListening) {
        stopListening();
    } else {
        startListening();
    }
}

// ============================================
// 3. TEXT-TO-SPEECH (Read responses aloud)
// ============================================

function speakText(text, lang = null) {
    if (!synthesis) {
        console.warn('Text-to-speech not supported');
        return;
    }
    
    // Cancel any ongoing speech
    synthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = lang || currentVoiceLang;
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;
    
    utterance.onend = function() {
        console.log('Finished speaking');
    };
    
    utterance.onerror = function(event) {
        console.error('Speech synthesis error:', event.error);
    };
    
    synthesis.speak(utterance);
}

function stopSpeaking() {
    if (synthesis) {
        synthesis.cancel();
    }
}

// ============================================
// 4. LANGUAGE SELECTOR IN SIDEBAR
// ============================================

function createLanguageSelector() {
    // This function creates the UI language selector
    // You should add this HTML to your sidebar:
    /*
    <div class="language-selector">
        <label data-translate="webpage_language">Webpage Language</label>
        <select id="uiLangSelect" onchange="handleUILangChange(this.value)">
            <option value="en">English</option>
            <option value="hi">Hindi (हिंदी)</option>
            <option value="ta">Tamil (தமிழ்)</option>
            <option value="te">Telugu (తెలుగు)</option>
            <option value="bn">Bengali (বাংলা)</option>
            <option value="mr">Marathi (मराठी)</option>
            <option value="gu">Gujarati (ગુજરાતી)</option>
            <option value="kn">Kannada (ಕನ್ನಡ)</option>
            <option value="ml">Malayalam (മലയാളം)</option>
            <option value="pa">Punjabi (ਪੰਜਾਬੀ)</option>
        </select>
    </div>
    */
}

function handleUILangChange(lang) {
    setUILanguage(lang);
}

function handleContentLangChange(lang) {
    fetch('/api/language', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ language: lang })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update voice language code
            updateVoiceLanguage(lang);
            showNotification('Content language updated', 'success');
        }
    })
    .catch(error => {
        console.error('Error setting content language:', error);
    });
}

function updateVoiceLanguage(lang) {
    const voiceCodes = {
        'en': 'en-US',
        'hi': 'hi-IN',
        'ta': 'ta-IN',
        'te': 'te-IN',
        'kn': 'kn-IN',
        'ml': 'ml-IN',
        'bn': 'bn-IN',
        'mr': 'mr-IN',
        'gu': 'gu-IN',
        'pa': 'pa-IN',
        'or': 'or-IN',
        'as': 'as-IN',
        'ur': 'ur-PK',
        'ne': 'ne-NP'
    };
    
    currentVoiceLang = voiceCodes[lang] || 'en-US';
    
    if (recognition) {
        recognition.lang = currentVoiceLang;
    }
}

// ============================================
// 5. UTILITY FUNCTIONS
// ============================================

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    
    // Style the notification
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        background: ${type === 'success' ? '#4CAF50' : type === 'error' ? '#f44336' : '#2196F3'};
        color: white;
        border-radius: 5px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        z-index: 10000;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// ============================================
// 6. INITIALIZE ON PAGE LOAD
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('Initializing translation and voice assistant...');
    
    // Initialize voice assistant
    initVoiceAssistant();
    
    // Load user preferences
    fetch('/api/user')
        .then(response => response.json())
        .then(data => {
            currentUILang = data.ui_language || 'en';
            currentVoiceLang = data.voice_code || 'en-US';
            
            // Set language selectors to current values
            const uiLangSelect = document.getElementById('uiLangSelect');
            const contentLangSelect = document.getElementById('contentLangSelect');
            
            if (uiLangSelect) {
                uiLangSelect.value = currentUILang;
            }
            
            if (contentLangSelect) {
                contentLangSelect.value = data.preferred_language || 'en';
            }
            
            // Apply translations
            if (currentUILang !== 'en') {
                translatePage(currentUILang);
            }
        })
        .catch(error => {
            console.error('Error loading user preferences:', error);
        });
    
    // Add voice button click handler
    const voiceBtn = document.getElementById('voiceBtn');
    if (voiceBtn) {
        voiceBtn.addEventListener('click', toggleVoiceInput);
    }
    
    // Add auto-speak for bot responses (optional)
    const originalAddMessage = window.addMessage;
    if (originalAddMessage) {
        window.addMessage = function(message, isUser) {
            originalAddMessage(message, isUser);
            
            // Speak bot responses if auto-speak is enabled
            const autoSpeakEnabled = document.getElementById('autoSpeak')?.checked;
            if (!isUser && autoSpeakEnabled) {
                speakText(message);
            }
        };
    }
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .listening {
        background: #f44336 !important;
        animation: pulse 1.5s infinite;
    }
    
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.7;
        }
    }
`;
document.head.appendChild(style);