from langchain.prompts import ChatPromptTemplate
from langchain.tools import tool
from config import llm, SERPER_API_KEY, WEATHER_API_KEY
import requests
import json
from typing import Optional

# ==================== Tools ====================

@tool
def search_hotels(location: str, budget: str, dates: str) -> str:
    """Search for hotels in a given location within budget constraints."""
    prompt = ChatPromptTemplate.from_template(
        """Based on these parameters, suggest 3-5 highly rated hotels:
        Location: {location}
        Budget: {budget}
        Dates: {dates}
        
        Provide hotel names, estimated prices, ratings, and key amenities."""
    )
    chain = prompt | llm
    result = chain.invoke({"location": location, "budget": budget, "dates": dates})
    return result.content

@tool
def get_weather(location: str, start_date: str, end_date: str) -> str:
    """Get weather forecast for a destination during travel dates."""
    try:
        # Using OpenWeatherMap One Call API
        base_url = "https://api.openweathermap.org/data/2.5/forecast"
        params = {
            "q": location,
            "appid": WEATHER_API_KEY,
            "units": "metric"
        }
        response = requests.get(base_url, params=params)
        if response.status_code == 200:
            data = response.json()
            weather_info = json.dumps(data.get("list", [])[:8], indent=2)  # 2-day forecast
            return f"Weather forecast for {location}:\n{weather_info}"
    except Exception as e:
        pass
    
    # Fallback: Use LLM to generate weather information
    prompt = ChatPromptTemplate.from_template(
        """Provide a realistic weather forecast for {location} from {start_date} to {end_date}.
        Include temperature ranges, precipitation chances, and packing recommendations."""
    )
    chain = prompt | llm
    result = chain.invoke({"location": location, "start_date": start_date, "end_date": end_date})
    return result.content

@tool
def search_restaurants(location: str, cuisine_type: str = "local") -> str:
    """Search for recommended restaurants and local food experiences."""
    prompt = ChatPromptTemplate.from_template(
        """Recommend 5-7 authentic restaurants in {location} specializing in {cuisine_type}.
        Include:
        - Restaurant names and types
        - Estimated price range
        - Signature dishes
        - Cultural etiquette tips
        - How to make reservations"""
    )
    chain = prompt | llm
    result = chain.invoke({"location": location, "cuisine_type": cuisine_type})
    return result.content

@tool
def get_activities(location: str, interests: str, trip_duration: str) -> str:
    """Get activity recommendations based on interests and trip duration."""
    prompt = ChatPromptTemplate.from_template(
        """Suggest unique activities and attractions in {location} for someone interested in {interests}.
        Trip duration: {trip_duration}
        
        Provide:
        - Activity names and descriptions
        - Estimated duration and cost
        - Best times to visit
        - Local tips
        - Transportation recommendations"""
    )
    chain = prompt | llm
    result = chain.invoke({"location": location, "interests": interests, "trip_duration": trip_duration})
    return result.content

@tool
def generate_itinerary(destination: str, duration: int, interests: str, budget: str) -> str:
    """Generate a detailed day-by-day travel itinerary."""
    prompt = ChatPromptTemplate.from_template(
        """Create a detailed {duration}-day itinerary for {destination}.
        Traveler interests: {interests}
        Budget level: {budget}
        
        Format each day with:
        - Morning activities
        - Lunch recommendations
        - Afternoon/evening activities
        - Dining suggestions
        - Estimated costs
        - Travel tips
        
        Consider cultural sensitivity and local customs."""
    )
    chain = prompt | llm
    result = chain.invoke({
        "duration": duration,
        "destination": destination,
        "interests": interests,
        "budget": budget
    })
    return result.content

@tool
def get_packing_list(destination: str, duration: int, weather: str, activities: str) -> str:
    """Generate a personalized packing list."""
    prompt = ChatPromptTemplate.from_template(
        """Create a comprehensive packing list for a {duration}-day trip to {destination}.
        Weather conditions: {weather}
        Planned activities: {activities}
        
        Include:
        - Clothing items (specific amounts)
        - Toiletries
        - Electronics
        - Documents
        - Activity-specific gear
        - Emergency items
        - Local-specific necessities"""
    )
    chain = prompt | llm
    result = chain.invoke({
        "duration": duration,
        "destination": destination,
        "weather": weather,
        "activities": activities
    })
    return result.content

@tool
def answer_travel_question(question: str, context: str = "") -> str:
    """Answer general travel questions with context from previous planning."""
    prompt = ChatPromptTemplate.from_template(
        """Answer this travel question based on provided context:
        Question: {question}
        Context: {context}
        
        Provide practical, helpful advice."""
    )
    chain = prompt | llm
    result = chain.invoke({"question": question, "context": context})
    return result.content

# ==================== Agent Creation ====================

class TravelAgent:
    def __init__(self, agent_type: str):
        self.agent_type = agent_type
        self.llm = llm
    
    def create_itinerary_agent(self):
        """Create the travel itinerary planning agent."""
        system_prompt = """You are an expert travel planner with years of experience crafting memorable itineraries.
        You consider traveler preferences, budget, cultural factors, and logistics.
        Always provide practical details like timing, costs, and transportation."""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", "{input}")
        ])
        return prompt | self.llm
    
    def create_hotel_agent(self):
        """Create the hotel recommendation agent."""
        system_prompt = """You are a hotel specialist who recommends accommodations based on location, budget, and preferences.
        You provide details on amenities, location highlights, and booking strategies.
        You consider both luxury and budget options."""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", "{input}")
        ])
        return prompt | self.llm
    
    def create_weather_agent(self):
        """Create the weather forecasting agent."""
        system_prompt = """You are a weather and climate expert for travelers.
        You provide accurate weather forecasts and advise on what to pack.
        You explain seasonal patterns and their impact on travel experiences."""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", "{input}")
        ])
        return prompt | self.llm
    
    def create_food_culture_agent(self):
        """Create the food and culture recommender agent."""
        system_prompt = """You are a cultural expert and food enthusiast.
        You recommend authentic local experiences, restaurants, and cultural etiquette.
        You provide insights into local customs and dining traditions.
        You help travelers respect and appreciate local cultures."""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", "{input}")
        ])
        return prompt | self.llm
    
    def create_chat_agent(self):
        """Create the conversational chat agent for follow-ups."""
        system_prompt = """You are a friendly and knowledgeable travel assistant.
        You answer follow-up questions about travel planning with helpful, practical advice.
        You maintain context from previous planning and provide consistent recommendations."""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", "{input}")
        ])
        return prompt | self.llm
