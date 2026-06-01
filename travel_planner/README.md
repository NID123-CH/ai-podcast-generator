# 🌍 AI-Powered Smart Travel Planner

A sophisticated multi-agent travel planning system built with LangGraph, LangChain, and Streamlit, powered by OpenAI's GPT-4.

## Features

### 🤖 Specialized AI Agents

1. **Travel Itinerary Agent** - Creates detailed day-by-day travel plans
2. **Hotel Recommendation Agent** - Finds suitable accommodations within budget
3. **Weather Forecaster Agent** - Provides weather forecasts and packing advice
4. **Food & Culture Recommender Agent** - Suggests authentic local experiences and restaurants
5. **Activities Agent** - Recommends attractions based on interests
6. **Packing List Generator** - Creates personalized packing checklists
7. **Chat Agent** - Answers follow-up questions conversationally

### 🎯 Key Capabilities

- ✅ End-to-end trip planning from destination to packing
- ✅ Weather-aware recommendations
- ✅ Budget-conscious hotel and restaurant suggestions
- ✅ Cultural sensitivity and local etiquette guidance
- ✅ Interactive Streamlit UI for easy planning
- ✅ Conversational follow-up Q&A
- ✅ Multi-agent orchestration with LangGraph

## Architecture

```
┌─────────────────────────────────────────────────────┐
│         Streamlit Web Interface                      │
└─────────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────┐
│         LangGraph State Machine                      │
│  (Orchestrates all agents in parallel/sequence)     │
└─────────────────────────────────────────────────────┘
         ↙        ↓        ↓        ↙      ↘
    ┌────────────────────────────────────────────────┐
    │    Specialized AI Agents (using LangChain)    │
    ├────────────────────────────────────────────────┤
    │ • Itinerary Planner    • Hotel Finder         │
    │ • Weather Forecaster   • Food & Culture       │
    │ • Activity Recommender • Packing List Gen     │
    │ • Chat Assistant                              │
    └────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────┐
│         OpenAI GPT-4 LLM Backend                    │
└─────────────────────────────────────────────────────┘
```

## Installation

### Prerequisites
- Python 3.10+
- OpenAI API Key
- Optional: Weather API Key (OpenWeatherMap or similar)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd travel_planner
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   SERPER_API_KEY=your_serper_api_key_here
   WEATHER_API_KEY=your_weather_api_key_here
   MODEL_NAME=gpt-4
   ```

## Usage

### Running the Application

```bash
streamlit run streamlit_app.py
```

The app will open at `http://localhost:8501`

### Using the Planner

1. **Enter Trip Details** (Tab 1)
   - Select destination
   - Choose dates
   - Specify duration, number of travelers
   - Select budget level and interests
   - Add any special requirements

2. **Generate Travel Plan** (Tab 1)
   - Click "Generate Travel Plan" button
   - AI agents work in parallel to generate:
     - Day-by-day itinerary
     - Hotel recommendations
     - Weather forecast
     - Food & culture insights
     - Activity suggestions
     - Packing checklist

3. **Review Results** (Tab 2)
   - Browse different plan sections
   - View detailed recommendations
   - See processing status

4. **Ask Follow-up Questions** (Tab 3)
   - Ask the chat agent anything about your trip
   - Get personalized answers based on your plan

5. **Save and Load Plans** (Tab 4)
   - Previously generated plans are automatically saved
   - Quickly switch between different trips

## File Structure

```
travel_planner/
├── config.py              # Configuration and LLM setup
├── agents.py              # Agent definitions and tools
├── graph.py               # LangGraph workflow orchestration
├── streamlit_app.py       # Streamlit web interface
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Components

### config.py
- OpenAI LLM initialization
- API key management
- Model configuration

### agents.py
Defines:
- 7 specialized agent functions
- 7 AI tools (search_hotels, get_weather, etc.)
- TravelAgent class for agent creation

### graph.py
Implements:
- TravelPlanState TypedDict for state management
- 7 nodes for each planning phase
- LangGraph workflow with parallel execution

### streamlit_app.py
Provides:
- 4-tab user interface
- Trip input form
- Results display
- Q&A chat interface
- Plan management

## API Integration

### OpenAI API
- Used for all LLM-powered agent reasoning
- Model: GPT-4 (configurable in .env)

### Optional: Weather API
- OpenWeatherMap for real weather data
- Falls back to LLM-generated weather if API unavailable

### Optional: Search API
- Google Serper for web search capabilities
- Used for finding current travel information

## Workflow Example

```
User Input: "Plan a 7-day trip to Tokyo for 2 people with moderate budget"
    ↓
[Itinerary Agent] → Creates day-by-day schedule
    ↓
[Hotel Agent] → Finds 3-5 hotels in budget range
[Weather Agent] → Gets Tokyo forecast for dates
[Activities Agent] → Suggests anime, temples, food tours
[Food & Culture Agent] → Recommends ramen shops, izakayas, etiquette tips
    ↓
[Packing Agent] → Creates checklist based on weather
    ↓
Results displayed in Streamlit tabs
    ↓
User can ask: "What's the best way to get from Haneda to Shibuya?"
    ↓
[Chat Agent] → Provides specific, contextual answer
```

## Customization

### Adding New Agents

1. Create a new node in `agents.py`:
```python
@tool
def new_agent_tool(param: str) -> str:
    """Tool description"""
    # Implementation
    pass
```

2. Add a node in `graph.py`:
```python
def new_agent_node(state: TravelPlanState) -> TravelPlanState:
    # Implementation
    return state
```

3. Wire it into the graph:
```python
workflow.add_node("new_agent", new_agent_node)
workflow.add_edge("previous_node", "new_agent")
```

### Changing the LLM

Edit `config.py` to use a different model:
```python
llm = ChatOpenAI(model="gpt-3.5-turbo")
```

## Performance Considerations

- **Parallel Execution**: Multiple agents run simultaneously after itinerary generation
- **Token Efficiency**: Prompts are structured to minimize token usage
- **Caching**: Session state preserves results to avoid redundant calls
- **API Rate Limiting**: Add delays if hitting rate limits

## Troubleshooting

### Issue: API Key Error
**Solution**: Ensure `.env` file has valid OpenAI API key

### Issue: Slow Response
**Solution**: Check internet connection and API quotas

### Issue: Missing Weather Data
**Solution**: Weather Agent falls back to LLM generation; Weather API is optional

## Future Enhancements

- [ ] Real-time flight price tracking
- [ ] Integration with booking APIs (Booking.com, Expedia)
- [ ] Multi-language support
- [ ] User preferences learning
- [ ] PDF itinerary export
- [ ] Mobile app version
- [ ] Collaborative trip planning
- [ ] Cost estimation and tracking

## Contributing

Contributions welcome! Areas for improvement:
- Additional data sources
- More specialized agents
- UI/UX enhancements
- Performance optimization

## License

MIT License - feel free to use this project for personal or commercial purposes.

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Built with ❤️ using LangChain, LangGraph, and Streamlit**
