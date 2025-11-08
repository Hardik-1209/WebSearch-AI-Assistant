import os
from chatbot import NaturalChatbot
from economic_political_assistant import EconomicPoliticalAssistant

def test_economic_political_assistant():
    """
    Test the Economic and Political Assistant functionality.
    """
    print("Testing Economic and Political Assistant...")
    
    # Sample documents
    sample_docs = [
        {
            "text": "Global economic growth is projected to slow from 3.5% in 2022 to 3.0% in 2023 and 2.9% in 2024.",
            "source": "International Monetary Fund",
            "year": "2023",
            "type": "report",
            "title": "World Economic Outlook",
            "url": "https://www.imf.org/en/Publications/WEO"
        },
        {
            "text": "Trade tensions between major economies continue to create uncertainty in global markets.",
            "source": "World Trade Organization",
            "year": "2023",
            "type": "report",
            "title": "Trade Policy Review",
            "url": "https://www.wto.org/english/tratop_e/tpr_e/tpr_e.htm"
        },
        {
            "text": "Economic policy uncertainty has significant effects on investment and employment decisions.",
            "source": "Baker et al.",
            "year": "2016",
            "type": "academic",
            "title": "Measuring Economic Policy Uncertainty",
            "author": "Baker, S., Bloom, N., & Davis, S.",
            "journal": "Quarterly Journal of Economics",
            "volume": "131",
            "issue": "4",
            "pages": "1593-1636"
        }
    ]
    
    # Initialize the assistant
    assistant = EconomicPoliticalAssistant()
    
    # Format references
    formatted_output = assistant.format_references(sample_docs)
    print("\nFormatted Output:")
    print(formatted_output)
    
    # Detect trends
    trends = assistant.detect_trends(sample_docs)
    print("\nDetected Trends:")
    for trend in trends:
        print(f"- {trend}")

def test_chatbot_integration():
    """
    Test the integration of the Economic and Political Assistant with the chatbot.
    """
    print("\nTesting Chatbot Integration...")
    
    try:
        # Initialize the chatbot
        chatbot = NaturalChatbot()
        
        # Test query
        query = "What is the economic outlook for the next year?"
        print(f"\nQuery: {query}")
        
        # Process the query
        response = chatbot.process_query(query)
        
        # Print the response
        print("\nResponse:")
        if response["status"] == "success":
            print(response["response"])
        else:
            print(f"Error: {response['message']}")
            
    except Exception as e:
        print(f"Error testing chatbot integration: {e}")

if __name__ == "__main__":
    # Test the Economic and Political Assistant
    test_economic_political_assistant()
    
    # Test the chatbot integration
    # Uncomment to test with actual API calls
    # test_chatbot_integration()