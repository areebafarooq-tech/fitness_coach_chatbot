
## 📁 **Fitness bot Backend README.md** 

```markdown
# FitBuddy Backend

The backend server for FitBuddy AI Fitness Coach, built with Flask and OpenRouter API.

## 🚀 Features

- **AI Chat Endpoint**: `/chat` - Process fitness-related queries
- **Conversation Memory**: JSON-based session management  
- **Reset Functionality**: `/reset` - Clear conversation history
- **Health Checks**: `/health` - Server status monitoring

## 🛠️ Tech Stack

- **Framework**: Flask
- **AI API**: OpenRouter (GPT-3.5-turbo)
- **Memory**: JSON file storage
- **CORS**: Flask-CORS for frontend communication

## 📦 Installation

1. **Clone repository**
bash
git clone <your-repo>
cd backend

2. **Install dependencies**
bash
pip install -r requirements.txT

3. **Environment Setup**
# Create .env file
OPENROUTER_API_KEY=your_api_key_here

4. **Run Server**
bash
python app.py


🔌 API Endpoints
POST /chat
Send message to fitness coach:
json
{
  "message": "Your fitness question",
  "session_id": "user123"
}

POST /reset
Clear conversation history:
json
{
  "session_id": "user123"
}

GET /health
Server status check


🗂️ Project Structure
fitness-coach-backend/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── memory.json        # Conversation storage
├──.gitignore
├──.env                 # Environment variables              
└── README.md           #Documentation