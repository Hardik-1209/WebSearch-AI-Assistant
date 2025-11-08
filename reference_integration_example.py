from chatbot import NaturalChatbot
from reference_formatter import format_references_for_groq
from typing import List, Dict
import os

# Example of how to integrate the reference formatter with the chatbot

def retrieve_from_vector_db(query: str) -> List[Dict]:
    """
    Mock function to simulate retrieving documents from a vector database.
    In a real implementation, this would query your FAISS/Chroma/Pinecone DB.
    
    Args:
        query: The user's query string
        
    Returns:
        List of document dictionaries with metadata
    """
    # This is just example data - in a real implementation, you would
    # retrieve relevant documents based on the query
    sample_docs = [
        {
            "text": "In 2019, Trump withdrew India's GSP trade benefits.",
            "source": "Reuters",
            "year": "2019",
            "type": "news",
            "title": "Trump Terminates India's GSP Status",
            "url": "https://www.reuters.com/article/us-india-trade-gsp"
        },
        {
            "text": "Trade wars can distort global growth and create uncertainty in markets.",
            "source": "Krugman et al.",
            "year": "2018",
            "type": "book",
            "title": "International Trade: Theory and Evidence",
            "author": "Krugman, P., Obstfeld, M., & Melitz, M.",
            "publisher": "Oxford University Press"
        },
        {
            "text": "India imposed retaliatory tariffs on 28 US products in June 2019.",
            "source": "The Hindu",
            "year": "2019",
            "type": "news",
            "title": "India Imposes Retaliatory Tariffs on US Goods",
            "url": "https://www.thehindu.com/business/Economy/india-imposes-tariffs-on-us/article"
        },
        {
            "text": "The US-India trade relationship remains complex with ongoing negotiations.",
            "source": "World Trade Organization",
            "year": "2023",
            "type": "report",
            "title": "Trade Policy Review: India",
            "url": "https://www.wto.org/english/tratop_e/tpr_e/tp_rep_e.htm"
        }
    ]
    
    return sample_docs


def enhanced_process_query(chatbot: NaturalChatbot, query: str) -> str:
    """
    Enhanced version of process_query that uses the reference formatter
    
    Args:
        chatbot: Instance of NaturalChatbot
        query: User's question
        
    Returns:
        AI response with formatted references
    """
    # 1. Retrieve relevant documents from vector DB
    retrieved_docs = retrieve_from_vector_db(query)
    
    # 2. Format the retrieved documents with references
    formatted_context = format_references_for_groq(retrieved_docs)
    
    # 3. Get response from the chatbot using the formatted context
    response = chatbot.get_response(query, formatted_context)
    
    return response


# Example usage
def main():
    # Initialize the chatbot
    api_key = os.environ.get("GROQ_API_KEY")
    chatbot = NaturalChatbot(api_key=api_key, web_search=False)
    
    # Example query
    query = "Will Trump reduce tariffs on India?"
    
    # Process the query with enhanced references
    response = enhanced_process_query(chatbot, query)
    
    print(f"Query: {query}\n")
    print(f"Response:\n{response}")


if __name__ == "__main__":
    main()