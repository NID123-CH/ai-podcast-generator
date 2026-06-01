import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load environment variables
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# Model Configuration
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2048"))

# Initialize LLM
llm = ChatOpenAI(
    model=MODEL_NAME,
    temperature=TEMPERATURE,
    max_tokens=MAX_TOKENS,
    api_key=OPENAI_API_KEY
)

# Agent Configuration
AGENT_CONFIG = {
    "itinerary": {
        "name": "Travel Itinerary Planner",
        "description": "Creates detailed day-by-day travel itineraries based on preferences"
    },
    "hotel": {
        "name": "Hotel Recommendation Agent",
        "description": "Finds and recommends suitable hotels based on location and budget"
    },
    "weather": {
        "name": "Weather Forecaster",
        "description": "Provides weather forecasts and conditions for travel destinations"
    },
    "food_culture": {
        "name": "Food & Culture Recommender",
        "description": "Offers insights into local cuisine, restaurants, and cultural etiquette"
    },
    "chat": {
        "name": "Chat Agent",
        "description": "Answers follow-up questions and provides additional travel information"
    }
}
