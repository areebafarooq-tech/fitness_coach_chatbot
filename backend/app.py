import os
import json
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import logging
from datetime import datetime
import time

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise RuntimeError("❌ OPENROUTER_API_KEY not found")

app = Flask(__name__)
CORS(app)

# Configuration
API_URL = "https://openrouter.ai/api/v1/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost:3000",
}

MEMORY_FILE = "memory.json"
MAX_HISTORY_ITEMS = 6

def load_memory():
    """Load conversation memory from JSON file"""
    try:
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}
    except Exception as e:
        logger.error(f"Error loading memory: {e}")
        return {}

def save_memory(mem):
    """Save conversation memory to JSON file"""
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(mem, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error saving memory: {e}")

def get_history(session_id="default"):
    """Get conversation history for a session"""
    mem = load_memory()
    return mem.get(session_id, [])

def set_history(session_id, history):
    """Set conversation history for a session"""
    mem = load_memory()
    mem[session_id] = history
    save_memory(mem)

def trim_messages(messages):
    """Trim conversation history"""
    if len(messages) <= MAX_HISTORY_ITEMS:
        return messages
        
    return messages[-MAX_HISTORY_ITEMS:]

@app.route("/chat", methods=["POST"])
def chat():
    """Chat endpoint"""
    start_time = time.time()
    
    try:
        data = request.get_json() or {}
        message = data.get("message", "").strip()
        session_id = data.get("session_id", "default")
        
        logger.info(f"Chat request - Session: {session_id}, Message: {message[:50]}...")

        if not message:
            return jsonify({"error": "No message provided"}), 400

        # Load conversation history
        history = get_history(session_id)
        
        # If this is a completely new session (after reset), start fresh
        if not history:
            # System prompt for new conversations
            system_prompt = {
                "role": "system", 
                "content": "You are FitBuddy, a friendly fitness coach. Help with workouts, nutrition, and motivation. If the user asks about previous conversations but there's no history, say this is a new conversation."
            }
            history = [system_prompt]

        # Add user message
        history.append({"role": "user", "content": message})
        
        # Trim history
        history = trim_messages(history)

        # API payload
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": history,
            "temperature": 0.7,
            "max_tokens": 600,
            "stream": False,
        }

        # API call
        logger.info("Calling OpenRouter API...")
        response = requests.post(API_URL, headers=HEADERS, json=payload, timeout=30)
        response.raise_for_status()
        
        response_data = response.json()
        reply = response_data["choices"][0]["message"]["content"]

        # Update history
        history.append({"role": "assistant", "content": reply})
        history = trim_messages(history)
        set_history(session_id, history)

        processing_time = time.time() - start_time
        logger.info(f"Response time: {processing_time:.2f}s")
        
        return jsonify({
            "reply": reply,
            "session_id": session_id,
            "processing_time": f"{processing_time:.2f}s"
        })

    except requests.exceptions.Timeout:
        logger.error("OpenRouter API timeout")
        return jsonify({"error": "Request timeout. Please try again."}), 504
        
    except requests.exceptions.RequestException as e:
        logger.error(f"OpenRouter API error: {e}")
        return jsonify({"error": "Service temporarily unavailable. Please try again."}), 500
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return jsonify({"error": "An unexpected error occurred. Please try again."}), 500

@app.route("/reset", methods=["POST"])
def reset():
    """Reset conversation history - COMPLETELY CLEARS EVERYTHING"""
    try:
        data = request.get_json() or {}
        session_id = data.get("session_id", "default")
        
        logger.info(f"COMPLETELY resetting memory for session: {session_id}")
        
        mem = load_memory()
        
        if session_id in mem:
            # COMPLETELY remove the session
            del mem[session_id]
            save_memory(mem)
            message = f"Conversation completely reset for session '{session_id}'. All history cleared."
            status = "success"
            logger.info(f"Successfully COMPLETELY reset session: {session_id}")
        else:
            message = f"No conversation history found for session '{session_id}'."
            status = "info"
            
        return jsonify({
            "status": status, 
            "message": message,
            "session_id": session_id
        })
        
    except Exception as e:
        logger.error(f"Reset error: {e}")
        return jsonify({
            "status": "error",
            "error": f"Reset failed: {str(e)}"
        }), 500

@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "FitBuddy Backend",
        "timestamp": datetime.now().isoformat()
    })

@app.route("/debug", methods=["GET"])
def debug_sessions():
    """Debug endpoint to see all sessions"""
    mem = load_memory()
    return jsonify({
        "sessions": list(mem.keys()),
        "total_sessions": len(mem)
    })

@app.route("/", methods=["GET"])
def home():
    """Root endpoint"""
    return jsonify({
        "message": "🏋️ FitBuddy Fitness Coach API",
        "status": "running",
        "endpoints": {
            "POST /chat": "Chat with fitness coach",
            "POST /reset": "Reset conversation",
            "GET /health": "Health check",
            "GET /debug": "Debug sessions"
        }
    })

if __name__ == "__main__":
    logger.info("🚀 Starting FitBuddy Server...")
    logger.info("✅ TRUE Reset functionality - Completely clears memory")
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)