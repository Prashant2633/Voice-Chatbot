import streamlit as st
import requests
import base64
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

# ---------------------------------------------------------
# Local Knowledge Base
# ---------------------------------------------------------
FAQ_DATA = [
    {
        "keywords": ["iso", "soc 2", "certified"],
        "answer": "Sarvam is ISO and SOC 2 Type II certified, ensuring enterprise-grade security from day one."
    },
    {
        "keywords": ["cloud", "sarvam cloud", "private cloud", "on-premises"],
        "answer": "Sarvam Cloud is fully managed and offers automatic scaling. Private Cloud (VPC) and On-Premises options are available for enterprise-grade security and full control."
    },
    {
        "keywords": ["customers", "tata capital", "testimonial"],
        "answer": "Sarvam's customers include Tata Capital, enabling multilingual interactions across consumer loan products and deepening engagement in a cost-effective manner."
    },
    {
        "keywords": ["samvaad", "conversational agents"],
        "answer": "Sarvam Samvaad is a product for conversational agents, fluent in India's languages and built for population-scale applications."
    },
    {
        "keywords": ["api", "pricing", "documentation"],
        "answer": "Sarvam offers API pricing and documentation on their website for text-to-speech, speech-to-text, and other services."
    },
    {
        "keywords": ["what is sarvam ai", "sarvam ai", "about sarvam ai"],
        "answer": "Sarvam AI is India's full-stack sovereign AI platform, developed and operated entirely in India. It offers state-of-the-art models for Indian languages, culture, and context, and provides products like conversational agents, text-to-speech, speech-to-text, vision, and dubbing APIs."
    }
]

# ---------------------------------------------------------
# API Helper Functions & Logic
# ---------------------------------------------------------

def transcribe_audio(audio_bytes):
    """Converts speech to text using Sarvam's saaras:v3 model."""
    url = "https://api.sarvam.ai/speech-to-text"
    headers = {"api-subscription-key": SARVAM_API_KEY}
    files = {"file": ("audio.wav", audio_bytes, "audio/wav")}
    data = {"model": "saaras:v3", "mode": "transcribe"}
    
    response = requests.post(url, headers=headers, files=files, data=data)
    
    if response.status_code == 200:
        return response.json().get("transcript", "")
    else:
        st.error(f"STT Error: {response.text}")
        return None

def synthesize_speech(text):
    """Converts text to speech using Sarvam's bulbul:v3 model."""
    url = "https://api.sarvam.ai/text-to-speech"
    headers = {
        "api-subscription-key": SARVAM_API_KEY,
        "Content-Type": "application/json"
    }
    
    payload = {
        "text": text,
        "target_language_code": "en-IN", 
        "model": "bulbul:v3",
        "speaker": "shubh" 
    }
    
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 200:
        audio_b64 = response.json().get("audios", [""])[0]
        return base64.b64decode(audio_b64)
    else:
        st.error(f"TTS Error: {response.text}")
        return None

def get_local_response(user_text):
    """Matches user input against the local FAQ dataset."""
    user_text_lower = user_text.lower()
    
    # Iterate through our knowledge base
    for item in FAQ_DATA:
        for keyword in item["keywords"]:
            if keyword.lower() in user_text_lower:
                return item["answer"]
                
    # Fallback response if no keywords are matched
    return "I am sorry, I can only answer questions about Sarvam AI based on my specific knowledge base. Could you try asking your question differently?"

# ---------------------------------------------------------
# Streamlit Frontend
# ---------------------------------------------------------

st.set_page_config(page_title="Sarvam Info Bot", page_icon="🎙️")
st.title("🎙️ Sarvam AI Voice Assistant")

# Initialize session state for the audio widget key to allow resetting
if "widget_key" not in st.session_state:
    st.session_state.widget_key = 0

# Top control bar with the Reset button
col1, col2 = st.columns([0.8, 0.2])
with col1:
    st.write("Ask me anything about Sarvam AI using voice or text!")
with col2:
    if st.button("🔄 Reset Input"):
        st.session_state.widget_key += 1
        st.rerun()

# Create tabs for a clean UI
tab_voice, tab_text = st.tabs(["🎙️ Voice", "⌨️ Text"])

user_input = None

# 1. Voice Input Handling
with tab_voice:
    audio_value = st.audio_input(
        "Record a voice message", 
        key=f"audio_{st.session_state.widget_key}"
    )
    if audio_value is not None:
        with st.spinner("Transcribing..."):
            user_input = transcribe_audio(audio_value.getvalue())

# 2. Text Input Handling
with tab_text:
    with st.form("text_form", clear_on_submit=True):
        typed_text = st.text_input("Type your message:")
        submitted = st.form_submit_button("Send")
        if submitted and typed_text.strip():
            user_input = typed_text.strip()

# 3. Main Processing Logic
if user_input:
    st.info(f"**You:** {user_input}")
    
    # Match against local data instead of an LLM
    response_text = get_local_response(user_input)
        
    st.success(f"**Assistant:** {response_text}")
    
    with st.spinner("Generating voice..."):
        audio_output = synthesize_speech(response_text)
        
    if audio_output:
        st.audio(audio_output, format="audio/wav", autoplay=True)