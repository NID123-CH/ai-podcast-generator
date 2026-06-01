import streamlit as st
import json
from datetime import datetime, timedelta
from typing import Dict, Any
from graph import travel_graph, TravelPlanState

# ==================== Streamlit Configuration ====================

st.set_page_config(
    page_title="🌍 AI Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding-top: 0rem;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1.25rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
    }
    .warning-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
    }
    </style>
""", unsafe_allow_html=True)

# ==================== Initialize Session State ====================

if 'planning_state' not in st.session_state:
    st.session_state.planning_state = None

if 'travel_plans' not in st.session_state:
    st.session_state.travel_plans = {}

if 'processing' not in st.session_state:
    st.session_state.processing = False

# ==================== Helper Functions ====================

def create_initial_state(destination: str, duration: int, travel_dates: str,
                         interests: str, budget: str, travelers: int) -> TravelPlanState:
    """Create initial state for travel planning."""
    return TravelPlanState(
        destination=destination,
        duration=duration,
        travel_dates=travel_dates,
        interests=interests,
        budget=budget,
        travelers=travelers,
        itinerary="",
        hotel_recommendations="",
        weather_forecast="",
        food_recommendations="",
        activities="",
        packing_list="",
        follow_up_question="",
        follow_up_answer="",
        messages=[],
        status="initialized"
    )

def process_travel_plan(state: TravelPlanState) -> Dict[str, Any]:
    """Process the travel plan through the graph."""
    try:
        result = travel_graph.invoke(state)
        return result
    except Exception as e:
        st.error(f"Error processing travel plan: {str(e)}")
        return None

def format_section(title: str, content: str, icon: str = "📌") -> None:
    """Format and display a section."""
    st.markdown(f"### {icon} {title}")
    st.markdown(content)
    st.markdown("---")

# ==================== Main App ====================

def main():
    # Header
    col1, col2 = st.columns([0.1, 0.9])
    with col1:
        st.markdown("✈️")
    with col2:
        st.title("AI-Powered Smart Travel Planner")
    
    st.markdown("""
    **Plan your perfect trip with AI agents specializing in:**
    - 🗺️ Itinerary Planning
    - 🏨 Hotel Recommendations
    - 🌦️ Weather Forecasting
    - 🍽️ Food & Culture Insights
    - 🎒 Packing Lists
    """)
    
    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📋 Trip Details", "🎯 Travel Plan", "💬 Ask Questions", "💾 Saved Plans"]
    )
    
    # ==================== Tab 1: Trip Details ====================
    with tab1:
        st.header("Enter Your Travel Details")
        
        col1, col2 = st.columns(2)
        
        with col1:
            destination = st.text_input(
                "🌍 Destination",
                placeholder="e.g., Paris, Tokyo, New York",
                key="destination"
            )
            
            start_date = st.date_input(
                "📅 Start Date",
                value=datetime.now() + timedelta(days=7)
            )
            
            duration = st.slider(
                "⏱️ Trip Duration (days)",
                min_value=1,
                max_value=30,
                value=7
            )
            
            interests = st.multiselect(
                "🎯 Interests",
                options=[
                    "Adventure",
                    "Cultural",
                    "Food & Cuisine",
                    "Nature & Hiking",
                    "Historical Sites",
                    "Nightlife",
                    "Beach & Relaxation",
                    "Shopping",
                    "Photography",
                    "Art & Museums"
                ],
                default=["Cultural", "Food & Cuisine"]
            )
        
        with col2:
            end_date = st.date_input(
                "📅 End Date",
                value=start_date + timedelta(days=duration)
            )
            
            travelers = st.number_input(
                "👥 Number of Travelers",
                min_value=1,
                max_value=20,
                value=1
            )
            
            budget = st.select_slider(
                "💰 Budget Level",
                options=["Budget", "Moderate", "Premium", "Luxury"],
                value="Moderate"
            )
            
            special_requirements = st.text_area(
                "✨ Special Requirements/Preferences",
                placeholder="e.g., vegetarian food, accessibility needs, avoid crowds",
                height=100
            )
        
        # Prepare travel dates string
        travel_dates = f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}"
        interests_str = ", ".join(interests) if interests else "General tourism"
        
        # Generate Plan Button
        if st.button("🚀 Generate Travel Plan", use_container_width=True, key="generate_btn"):
            if not destination:
                st.error("Please enter a destination")
            else:
                st.session_state.processing = True
                
                with st.spinner("🤖 AI agents are planning your perfect trip..."):
                    # Create initial state
                    initial_state = create_initial_state(
                        destination=destination,
                        duration=duration,
                        travel_dates=travel_dates,
                        interests=interests_str,
                        budget=budget,
                        travelers=travelers
                    )
                    
                    # Process through graph
                    result = process_travel_plan(initial_state)
                    
                    if result:
                        st.session_state.planning_state = result
                        st.session_state.travel_plans[destination] = result
                        st.success("✅ Travel plan generated successfully!")
                        st.info("Switch to the 'Travel Plan' tab to view detailed recommendations.")
                    else:
                        st.error("Failed to generate travel plan")
                
                st.session_state.processing = False
    
    # ==================== Tab 2: Travel Plan ====================
    with tab2:
        if st.session_state.planning_state:
            state = st.session_state.planning_state
            
            st.header(f"🗺️ Your Travel Plan to {state['destination']}")
            
            # Trip Summary
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("📍 Destination", state['destination'])
            with col2:
                st.metric("⏱️ Duration", f"{state['duration']} days")
            with col3:
                st.metric("👥 Travelers", state['travelers'])
            with col4:
                st.metric("💰 Budget", state['budget'])
            
            st.divider()
            
            # Create tabs for different sections
            col_tabs = st.tabs([
                "📅 Itinerary",
                "🏨 Hotels",
                "🌦️ Weather",
                "🍽️ Food",
                "🎯 Activities",
                "🎒 Packing"
            ])
            
            with col_tabs[0]:
                if state['itinerary']:
                    st.markdown(state['itinerary'])
                else:
                    st.info("Generating itinerary...")
            
            with col_tabs[1]:
                if state['hotel_recommendations']:
                    st.markdown(state['hotel_recommendations'])
                else:
                    st.info("Finding hotels...")
            
            with col_tabs[2]:
                if state['weather_forecast']:
                    st.markdown(state['weather_forecast'])
                else:
                    st.info("Retrieving weather forecast...")
            
            with col_tabs[3]:
                if state['food_recommendations']:
                    st.markdown(state['food_recommendations'])
                else:
                    st.info("Finding food recommendations...")
            
            with col_tabs[4]:
                if state['activities']:
                    st.markdown(state['activities'])
                else:
                    st.info("Getting activity recommendations...")
            
            with col_tabs[5]:
                if state['packing_list']:
                    st.markdown(state['packing_list'])
                else:
                    st.info("Generating packing list...")
            
            # Processing Status
            st.divider()
            st.subheader("📊 Processing Status")
            for message in state['messages']:
                if "✓" in message:
                    st.success(message)
                elif "✗" in message:
                    st.error(message)
                else:
                    st.info(message)
        else:
            st.info("👈 Generate a travel plan first from the 'Trip Details' tab")
    
    # ==================== Tab 3: Ask Questions ====================
    with tab3:
        st.header("💬 Ask Follow-up Questions")
        
        if st.session_state.planning_state:
            state = st.session_state.planning_state
            
            st.info(f"Ask any questions about your trip to {state['destination']}")
            
            question = st.text_area(
                "Your Question:",
                placeholder="e.g., What's the best way to get from the airport to the hotel?",
                height=100
            )
            
            if st.button("🤔 Get Answer", use_container_width=True):
                if question:
                    with st.spinner("Chat agent is thinking..."):
                        state['follow_up_question'] = question
                        result = process_travel_plan(state)
                        
                        if result and result.get('follow_up_answer'):
                            st.session_state.planning_state = result
                            st.markdown("### 🤖 Assistant:")
                            st.markdown(result['follow_up_answer'])
                else:
                    st.warning("Please enter a question")
        else:
            st.info("👈 Generate a travel plan first from the 'Trip Details' tab")
    
    # ==================== Tab 4: Saved Plans ====================
    with tab4:
        st.header("💾 Saved Travel Plans")
        
        if st.session_state.travel_plans:
            for destination, plan in st.session_state.travel_plans.items():
                with st.expander(f"📍 {destination} - {plan['duration']} days"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Duration:** {plan['duration']} days")
                        st.write(f"**Travelers:** {plan['travelers']}")
                        st.write(f"**Budget:** {plan['budget']}")
                    with col2:
                        st.write(f"**Dates:** {plan['travel_dates']}")
                        st.write(f"**Interests:** {plan['interests']}")
                    
                    if st.button(f"Load {destination}", key=f"load_{destination}"):
                        st.session_state.planning_state = plan
                        st.success("Plan loaded! View it in the 'Travel Plan' tab.")
        else:
            st.info("No saved plans yet. Generate a travel plan to save it here.")

if __name__ == "__main__":
    main()
