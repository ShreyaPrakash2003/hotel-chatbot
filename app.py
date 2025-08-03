from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

app = FastAPI()

# ✅ CORS configuration
origins = [
    "http://localhost:5173",
    "https://vacayvault-frontend.vercel.app"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # You can also use ["*"] for testing purposes
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

chat_history = []

# Supported cities/states list
cities_states = [
    "mumbai", "delhi", "bangalore", "hyderabad", "ahmedabad", "chennai", "kolkata",
    "pune", "jaipur", "lucknow", "kanpur", "nagpur", "indore", "thane", "bhopal",
    "patna", "vadodara", "ghaziabad", "ludhiana", "agra", "nashik", "faridabad",
    "meerut", "rajkot", "kalyan", "vasai", "varanasi", "srinagar", "dhanbad",
    "amritsar", "allahabad", "ranchi", "howrah", "coimbatore", "jabalpur", "gwalior",
    "vijayawada", "jodhpur", "madurai", "raipur", "kota", "guwahati", "chandigarh",
    "solapur", "hubli", "tiruchirappalli", "bareilly", "moradabad", "mysore", "gurgaon",
    "aligarh", "jalandhar", "bhubaneswar", "salem", "warangal", "guntur", "bhiwandi",
    "noida", "kochi", "bhavnagar", "dehradun", "asansol", "ajmer", "nellore", "jamnagar"
]

# Pydantic model for user input
class UserMessage(BaseModel):
    message: str

# Chat endpoint
@app.post("/chat")
async def chat(user_message: UserMessage):
    user_input = user_message.message.lower()
    chat_history.append({"role": "user", "text": user_input})

    # 1. Greet or introduce
    if user_input.strip() in ["hi", "hello", "hey", "hii"]:
        prompt = (
            "Hello! 👋 I'm your hotel management assistant at **QuickStay**.\n"
            "I can help you with bookings, hotel availability, and general info. How may I assist you today?"
        )
        chat_history.append({"role": "assistant", "text": prompt})
        return {"response": prompt}

    # 2. Contact prompt
    if "contact" in user_input:
        prompt = (
            "Here are the contact details of the hotel owner:\n"
            "📧 Email: shreyaprakash@gmail.com\n"
            "📞 Phone: 1234567890"
        )
        chat_history.append({"role": "assistant", "text": prompt})
        return {"response": prompt}

    # 3. City/state-based hotel redirection
    if any(location in user_input for location in cities_states) or "hotel" in user_input or "rooms" in user_input:
        prompt = (
            "We offer luxurious stays in many cities across India. 🏨\n"
            "You can explore available rooms here:\n"
            "🔗 https://vacayvault-frontend.vercel.app/rooms"
        )
        chat_history.append({"role": "assistant", "text": prompt})
        return {"response": prompt}

    # 4. Booking related queries
    if any(keyword in user_input for keyword in ["my booking", "my bookings", "my reservation", "reservation"]):
        prompt = (
            "To check your current reservations, please visit:\n"
            "🔗 https://vacayvault-frontend.vercel.app/my-bookings"
        )
        chat_history.append({"role": "assistant", "text": prompt})
        return {"response": prompt}

    # 5. Default fallback using Gemini
    default_prompt = (
        "You are a professional hotel manager at QuickStay and reply only in 2-3 lines.\n"
        "Respond professionally and helpfully to the following customer query: \n"
        f"{user_input}"
    )

    response = model.generate_content(default_prompt)
    chat_history.append({"role": "assistant", "text": response.text})
    return {"response": response.text}
