import sys
from chatbot import NaturalChatbot
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    print("Initializing AI Assistant...")
    try:
        # Initialize the chatbot
        chatbot = NaturalChatbot()
        print("AI Assistant initialized successfully!")
        print("Ask me anything for a helpful, informative response!")
        print("Type 'exit' or 'quit' to end the conversation.")
        print("-" * 50)
        
        # Main conversation loop
        while True:
            # Get user input
            user_input = input("\nYou: ").strip()
            
            # Check for exit command
            if user_input.lower() in ['exit', 'quit']:
                print("\nGoodbye!")
                break
            
            # Process the query
            print("\nTRUMP: ", end="")
            result = chatbot.process_query(user_input)
            
            # Display the response
            if result["status"] == "success":
                print(result["response"])
            else:
                print(f"Error: {result['message']}")
                
    except Exception as e:
        print(f"Error initializing chatbot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()