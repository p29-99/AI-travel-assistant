# AI Travel Assistant

## Overview
An AI-powered travel planning application that helps users create personalized travel itineraries through an interactive chatbot.

The project combines Python, Google's Gemini API, Pydantic, and Streamlit to collect travel preferences and generate structured daily travel plans.

## Features
- Interactive AI-powered travel planning.
- Conversational interface to collect travel preferences.
- Conversation history and memory.
- Structured itinerary generation using Pydantic.
- JSON-formatted travel itinerary output.
- Streamlit-based user interface.

## Technologies Used
- Python
- Google Gemini API
- Pydantic
- Streamlit
- Jupyter Notebook

## Project Structure

```text
AI-Travel-Assistant/
│
├── Travel_Assistant.ipynb   # Chatbot logic and itinerary generation
├── app.py                   # Streamlit application
├── requirements.txt         # Project dependencies
├── README.md                # Project documentation
```

## Installation

1. Clone the repository:

```bash
git clone <your-repository-url>
```

2. Navigate to the project directory:

```bash
cd AI-Travel-Assistant
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure your API keys using environment variables in a `.env` file.

## Run the Application

Launch the Streamlit application:

```bash
streamlit run app.py
```

## How It Works

1. Users interact with the travel assistant through the Streamlit interface.
2. The chatbot collects destination, travel duration, budget, and activity preferences.
3. The AI processes the conversation and generates a personalized itinerary.
4. The final itinerary is structured using a Pydantic schema.

## Future Enhancements
- Real-time weather integration.
- Flight and hotel recommendations.
- Interactive maps and destination recommendations.
