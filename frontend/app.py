# frontend/app.py - FitBuddy Fitness Coach
import streamlit as st
import requests
import os
from datetime import datetime
from dotenv import load_dotenv
import time

load_dotenv()
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:5000")

st.set_page_config(
    page_title="FitBuddy Chatbot", 
    page_icon="💪", 
    layout="centered",
    initial_sidebar_state="expanded"
)

# --- Custom CSS ---
st.markdown("""
    <style>
    .title {
        text-align: center;
        font-size: 2.5rem;
        font-weight: 800;
        color: #2C3E50;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        text-align: center;
        font-size: 1.1rem;
        color: #5D6D7E;
        margin-bottom: 2rem;
        font-weight: 400;
    }
     
    .user-bubble {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 16px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0;
        max-width: 80%;
        margin-left: auto;
    }
    
    .coach-bubble {
        background: #4CAF50;
        color: white;
        padding: 12px 16px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 0;
        max-width: 80%;
        margin-right: auto;
    }
    
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 12px 20px;
        font-weight: 500;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
            
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    </style>
""", unsafe_allow_html=True)

# --- Title Section ---
st.markdown("<div class='title'>🤖 FitBuddy — Your AI Fitness Coach</div>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Get personalized workout plans, nutrition advice, and motivational support! 💪</p>", unsafe_allow_html=True)

# --- Session State Initialization ---
if "session_id" not in st.session_state:
    st.session_state.session_id = f"user_{int(time.time())}"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "processing_time" not in st.session_state:
    st.session_state.processing_time = None

# --- Sidebar Settings ---
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    
    st.session_state.session_id = st.text_input(
        "Session ID", 
        value=st.session_state.session_id,
        help="Change this to start a completely new conversation"
    )
    
    st.markdown("### 💬 Response Style")
    reply_style = st.radio(
        "Choose response length:",
        ["Short", "Medium", "Detailed"],
        index=1
    )
    
    # Reset Conversation - SIMPLE AND RELIABLE
    st.markdown("---")
    if st.button("🔄 Reset Conversation", use_container_width=True, type="primary"):
        try:
            with st.spinner("Resetting conversation..."):
                reset_response = requests.post(
                    f"{BACKEND_URL}/reset",
                    json={"session_id": st.session_state.session_id},
                    timeout=10
                )
                
                if reset_response.status_code == 200:
                    reset_data = reset_response.json()
                    # COMPLETELY clear frontend messages
                    st.session_state.messages = []
                    st.session_state.processing_time = None
                    st.success(f"✅ {reset_data.get('message', 'Conversation completely reset!')}")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"❌ Reset failed with status: {reset_response.status_code}")
                    
        except requests.exceptions.ConnectionError:
            st.error("🔌 Cannot connect to backend server. Make sure it's running on port 5000.")
        except requests.exceptions.Timeout:
            st.error("⏰ Reset request timed out. Please try again.")
        except Exception as e:
            st.error(f"❌ Reset error: {str(e)}")

# --- Message Sending Function ---
def send_message(message: str):
    """Send user message to backend"""
    
    # Simple style instructions
    style_prompt = {
        "Short": "Reply briefly in 2-3 sentences.",
        "Medium": "Reply in 1-2 paragraphs.",
        "Detailed": "Give a detailed answer with examples."
    }[reply_style]

    styled_message = f"{message}\n\nPlease respond in {reply_style.lower()} format: {style_prompt}"
    
    payload = {
        "message": styled_message, 
        "session_id": st.session_state.session_id
    }
    
    try:
        # Show loading spinner
        with st.spinner("💪 FitBuddy is thinking..."):
            start_time = time.time()
            
            res = requests.post(
                f"{BACKEND_URL}/chat", 
                json=payload, 
                timeout=30
            )
            
            if res.status_code == 200:
                data = res.json()
                processing_time = time.time() - start_time
                st.session_state.processing_time = f"{processing_time:.2f}s"
                reply = data.get("reply", "No response received")
            else:
                reply = f"❌ Server error: {res.status_code}"

        # Save messages
        current_time = datetime.now().strftime("%H:%M")
        st.session_state.messages.append(("You", message, current_time))
        st.session_state.messages.append(("Coach", reply, current_time))
        
    except requests.exceptions.Timeout:
        error_msg = "⏰ Request timeout. Please try again."
        current_time = datetime.now().strftime("%H:%M")
        st.session_state.messages.append(("You", message, current_time))
        st.session_state.messages.append(("Coach", error_msg, current_time))
        
    except requests.exceptions.ConnectionError:
        error_msg = "🔌 Connection error. Please check if backend is running."
        current_time = datetime.now().strftime("%H:%M")
        st.session_state.messages.append(("You", message, current_time))
        st.session_state.messages.append(("Coach", error_msg, current_time))
        
    except Exception as e:
        error_msg = f"⚠️ Error: {str(e)}"
        current_time = datetime.now().strftime("%H:%M")
        st.session_state.messages.append(("You", message, current_time))
        st.session_state.messages.append(("Coach", error_msg, current_time))

# --- Quick Prompts ---
st.markdown("### ⚡ Quick Prompts")
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🏋️ 3-Day Workout", use_container_width=True):
        send_message("Create a 3-day beginner workout plan with minimal equipment. Include exercises, sets, and reps.")
        st.rerun()
with col2:
    if st.button("🥗 7-Day Meal Plan", use_container_width=True):
        send_message("Provide a simple 7-day meal plan for weight loss around 1800 calories per day. Include breakfast, lunch, dinner and snacks.")
        st.rerun()
with col3:
    if st.button("💡 Fitness Tips", use_container_width=True):
        send_message("Share 5 essential fitness tips for beginners.")
        st.rerun()

# --- Performance Indicator ---
if st.session_state.processing_time:
    st.caption(f"⚡ Last response: {st.session_state.processing_time}")

# --- Chat Input ---
st.markdown("---")
if user_input := st.chat_input("💬 Ask your fitness coach..."):
    send_message(user_input)
    st.rerun()

# --- Conversation Display ---
st.markdown("### 💭 Conversation")
if not st.session_state.messages:
    st.info("👋 Hello! I'm FitBuddy. Ask me about workouts, nutrition, or get motivated!")

# Display messages
for sender, msg, ts in st.session_state.messages:
    if sender == "You":
        st.markdown(
            f"<div class='user-bubble'>"
            f"<strong>You [{ts}]</strong><br>{msg}"
            f"</div>", 
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"<div class='coach-bubble'>"
            f"<strong>Coach [{ts}]</strong><br>{msg}"
            f"</div>", 
            unsafe_allow_html=True
        )

# Auto-scroll
if st.session_state.messages:
    st.markdown(
        """
        <script>
        window.scrollTo(0, document.body.scrollHeight);
        </script>
        """,
        unsafe_allow_html=True
    )

# --- Footer ---
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; font-size: 0.8rem;'>"
    "💪 FitBuddy AI Fitness Coach"
    "</div>",
    unsafe_allow_html=True
)