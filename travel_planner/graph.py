from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Any
from agents import TravelAgent, search_hotels, get_weather, search_restaurants, get_activities, generate_itinerary, get_packing_list, answer_travel_question

# ==================== State Definition ====================

class TravelPlanState(TypedDict):
    """State object for the travel planning workflow."""
    destination: str
    duration: int
    travel_dates: str
    interests: str
    budget: str
    travelers: int
    
    # Results from different agents
    itinerary: str
    hotel_recommendations: str
    weather_forecast: str
    food_recommendations: str
    activities: str
    packing_list: str
    
    # Follow-up questions
    follow_up_question: str
    follow_up_answer: str
    
    # Metadata
    messages: List[str]
    status: str

# ==================== Graph Nodes ====================

def itinerary_node(state: TravelPlanState) -> TravelPlanState:
    """Generate travel itinerary."""
    try:
        agent = TravelAgent("itinerary")
        itinerary_agent = agent.create_itinerary_agent()
        
        result = generate_itinerary(
            destination=state["destination"],
            duration=state["duration"],
            interests=state["interests"],
            budget=state["budget"]
        )
        
        state["itinerary"] = result
        state["messages"].append(f"✓ Itinerary generated for {state['destination']}")
    except Exception as e:
        state["messages"].append(f"✗ Error generating itinerary: {str(e)}")
        state["itinerary"] = "Error generating itinerary"
    
    return state

def hotel_node(state: TravelPlanState) -> TravelPlanState:
    """Recommend hotels."""
    try:
        agent = TravelAgent("hotel")
        hotel_agent = agent.create_hotel_agent()
        
        result = search_hotels(
            location=state["destination"],
            budget=state["budget"],
            dates=state["travel_dates"]
        )
        
        state["hotel_recommendations"] = result
        state["messages"].append(f"✓ Hotel recommendations found for {state['destination']}")
    except Exception as e:
        state["messages"].append(f"✗ Error finding hotels: {str(e)}")
        state["hotel_recommendations"] = "Error finding hotels"
    
    return state

def weather_node(state: TravelPlanState) -> TravelPlanState:
    """Get weather forecast."""
    try:
        agent = TravelAgent("weather")
        weather_agent = agent.create_weather_agent()
        
        dates = state["travel_dates"].split(" to ")
        result = get_weather(
            location=state["destination"],
            start_date=dates[0] if len(dates) > 0 else "",
            end_date=dates[1] if len(dates) > 1 else ""
        )
        
        state["weather_forecast"] = result
        state["messages"].append(f"✓ Weather forecast retrieved for {state['destination']}")
    except Exception as e:
        state["messages"].append(f"✗ Error getting weather: {str(e)}")
        state["weather_forecast"] = "Error getting weather forecast"
    
    return state

def food_culture_node(state: TravelPlanState) -> TravelPlanState:
    """Get food and culture recommendations."""
    try:
        agent = TravelAgent("food_culture")
        food_culture_agent = agent.create_food_culture_agent()
        
        result = search_restaurants(
            location=state["destination"],
            cuisine_type="local"
        )
        
        state["food_recommendations"] = result
        state["messages"].append(f"✓ Food & culture recommendations found")
    except Exception as e:
        state["messages"].append(f"✗ Error getting food recommendations: {str(e)}")
        state["food_recommendations"] = "Error getting recommendations"
    
    return state

def activities_node(state: TravelPlanState) -> TravelPlanState:
    """Get activity recommendations."""
    try:
        result = get_activities(
            location=state["destination"],
            interests=state["interests"],
            trip_duration=f"{state['duration']} days"
        )
        
        state["activities"] = result
        state["messages"].append(f"✓ Activity recommendations generated")
    except Exception as e:
        state["messages"].append(f"✗ Error getting activities: {str(e)}")
        state["activities"] = "Error getting activities"
    
    return state

def packing_list_node(state: TravelPlanState) -> TravelPlanState:
    """Generate packing list."""
    try:
        result = get_packing_list(
            destination=state["destination"],
            duration=state["duration"],
            weather=state.get("weather_forecast", "Moderate temperatures"),
            activities=state.get("activities", "Mixed activities")
        )
        
        state["packing_list"] = result
        state["messages"].append(f"✓ Packing list generated")
    except Exception as e:
        state["messages"].append(f"✗ Error generating packing list: {str(e)}")
        state["packing_list"] = "Error generating packing list"
    
    return state

def follow_up_node(state: TravelPlanState) -> TravelPlanState:
    """Answer follow-up questions."""
    if not state.get("follow_up_question"):
        return state
    
    try:
        context = f"""
        Destination: {state['destination']}
        Duration: {state['duration']} days
        Interests: {state['interests']}
        Budget: {state['budget']}
        Itinerary: {state.get('itinerary', '')[:500]}...
        """
        
        result = answer_travel_question(
            question=state["follow_up_question"],
            context=context
        )
        
        state["follow_up_answer"] = result
        state["messages"].append(f"✓ Follow-up question answered")
    except Exception as e:
        state["messages"].append(f"✗ Error answering question: {str(e)}")
        state["follow_up_answer"] = "Error answering question"
    
    return state

# ==================== Build Graph ====================

def build_travel_graph():
    """Build the LangGraph workflow for travel planning."""
    workflow = StateGraph(TravelPlanState)
    
    # Add nodes
    workflow.add_node("itinerary", itinerary_node)
    workflow.add_node("hotel", hotel_node)
    workflow.add_node("weather", weather_node)
    workflow.add_node("food_culture", food_culture_node)
    workflow.add_node("activities", activities_node)
    workflow.add_node("packing_list", packing_list_node)
    workflow.add_node("follow_up", follow_up_node)
    
    # Set entry point
    workflow.set_entry_point("itinerary")
    
    # Add edges for parallel execution
    workflow.add_edge("itinerary", "hotel")
    workflow.add_edge("itinerary", "weather")
    workflow.add_edge("itinerary", "activities")
    workflow.add_edge("itinerary", "food_culture")
    
    workflow.add_edge("hotel", "packing_list")
    workflow.add_edge("weather", "packing_list")
    workflow.add_edge("activities", "packing_list")
    workflow.add_edge("food_culture", "packing_list")
    
    workflow.add_edge("packing_list", "follow_up")
    workflow.add_edge("follow_up", END)
    
    # Compile the graph
    graph = workflow.compile()
    return graph

# Get the compiled graph
travel_graph = build_travel_graph()
