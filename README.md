# WebSearch AI Assistant

An AI assistant that uses the Groq API and real-time web search to provide accurate, fact-based answers to user questions. This AI responds to questions with helpful, informative responses grounded in current information from the web.

## Features

- Web-based chat interface
- Real-time web search integration for up-to-date information
- Fact-grounded responses with cited sources
- Secure API key handling
- Error handling and response validation
- Available as both web interface and CLI
- Provides accurate, informative responses without personality emulation

## Prerequisites

- Python 3.8 or higher
- Groq API key

## Installation

1. Clone the repository

```bash
git clone <repository-url>
cd gpt
```

2. Create a virtual environment and activate it

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. Install dependencies

```bash
pip install -r requirements.txt
```

4. Set up environment variables

Create a `.env` file in the project root with your Groq API key:

```
GROQ_API_KEY=your_groq_api_key_here
```

## Usage

1. Start the Flask application

```bash
python app.py
```

2. Open your web browser and navigate to `http://localhost:5000`

3. Start chatting with the AI about any topic

## API Endpoints

- `GET /` - Web interface for the chatbot
- `POST /api/chat` - API endpoint for sending messages to the chatbot
  - Request body: `{"message": "your message here"}`
  - Response: `{"status": "success", "response": "chatbot response"}`
- `GET /api/health` - Health check endpoint

## Project Structure

```
.
├── .env                  # Environment variables (not in version control)
├── .gitignore           # Git ignore file
├── README.md            # Project documentation
├── app.py               # Flask web application
├── chatbot.py           # Chatbot implementation with Groq API integration
├── requirements.txt     # Python dependencies
└── templates/           # HTML templates
    └── index.html       # Chat interface
```

## Future Enhancements

- Add support for more specialized domains
- Implement user authentication
- Add conversation history storage
- Enhance the UI with more features
- Implement more sophisticated NLP for query understanding

## Note on API Key and Model

The application uses the `llama-3.3-70b-versatile` model from Groq, which is the recommended replacement for the deprecated `llama3-70b-8192` model.

## Security Considerations

- The API key is stored in an environment variable and not hardcoded
- The `.env` file is excluded from version control
- Input validation is implemented to prevent injection attacks

## License

[MIT](LICENSE)