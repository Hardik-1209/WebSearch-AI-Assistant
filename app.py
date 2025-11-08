from flask import Flask, request, jsonify, render_template, session
from chatbot import NaturalChatbot
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'trump-ai-secret-key')

# Set application title
app.config['APP_TITLE'] = 'WebSearch AI Assistant'

# Initialize the chatbot
try:
    chatbot = NaturalChatbot()
    print("AI Assistant initialized successfully!")
except Exception as e:
    print(f"Error initializing chatbot: {e}")
    chatbot = None

@app.route('/')
def index():
    """Render the main chat interface"""
    # Initialize chat history if it doesn't exist
    if 'chat_history' not in session:
        session['chat_history'] = []
    return render_template('index.html', chat_history=session['chat_history'])

@app.route('/api/chat', methods=['POST'])
def chat():
    """API endpoint to process chat messages"""
    if not chatbot:
        return jsonify({
            "status": "error",
            "message": "Chatbot is not initialized. Check server logs."
        }), 500
    
    # Get the message from the request
    data = request.json
    if not data or 'message' not in data:
        return jsonify({
            "status": "error",
            "message": "No message provided"
        }), 400
    
    # Process the message with the chatbot
    result = chatbot.process_query(data['message'])
    
    # Store the conversation in session
    if 'chat_history' not in session:
        session['chat_history'] = []
    
    # Add the new messages to history
    session['chat_history'].append({
        "role": "user",
        "content": data['message']
    })
    
    if result["status"] == "success":
        session['chat_history'].append({
            "role": "bot",
            "content": result["response"]
        })
        # Save the session
        session.modified = True
    
    # Return the response
    return jsonify(result)

@app.route('/api/clear-history', methods=['POST'])
def clear_history():
    """API endpoint to clear chat history"""
    session['chat_history'] = []
    return jsonify({"status": "success", "message": "Chat history cleared"})

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    if chatbot:
        return jsonify({"status": "healthy"}), 200
    else:
        return jsonify({"status": "unhealthy", "message": "Chatbot not initialized"}), 500

if __name__ == '__main__':
    # Get port from environment variable or use default
    port = int(os.environ.get('PORT', 5000))
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=port, debug=True)