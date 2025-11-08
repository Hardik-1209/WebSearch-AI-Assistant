import unittest
from chatbot import TrumpChatbot
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class TestTrumpChatbot(unittest.TestCase):
    
    def setUp(self):
        # Skip tests if no API key is available
        if not os.getenv("GROQ_API_KEY"):
            self.skipTest("GROQ_API_KEY environment variable not set")
        
        # Initialize the chatbot
        self.chatbot = TrumpChatbot()
    
    def test_initialization(self):
        """Test that the chatbot initializes correctly"""
        self.assertIsNotNone(self.chatbot)
        self.assertIsNotNone(self.chatbot.client)
        self.assertEqual(self.chatbot.model, "llama-3.3-70b-versatile")
    
    def test_is_about_trump(self):
        """Test the is_about_trump method"""
        # All queries are now considered about Trump since the AI responds as Trump
        # But we'll keep this test for backward compatibility
        self.assertTrue(self.chatbot.is_about_trump("Tell me about Donald Trump"))
        self.assertTrue(self.chatbot.is_about_trump("What did Trump do during his presidency?"))
        self.assertTrue(self.chatbot.is_about_trump("President Trump's policies"))
        self.assertTrue(self.chatbot.is_about_trump("The 45th president's views"))
        
        # These should now also return true since all queries go to Trump AI
        self.assertTrue(self.chatbot.is_about_trump("Tell me about Joe Biden"))
        self.assertTrue(self.chatbot.is_about_trump("What's the weather like?"))
    
    def test_process_query_not_about_trump(self):
        """Test processing a query not about Trump"""
        # Now all queries should be processed as Trump, so we're testing for a successful response
        # rather than a redirection message
        result = self.chatbot.process_query("Tell me about the weather")
        self.assertEqual(result["status"], "success")
        # The response should now be in Trump's style rather than a redirection
        self.assertNotIn("specialized in answering questions about Donald Trump", result["response"])
    
    def test_api_integration(self):
        """Test basic API integration with a simple query"""
        # This is a simple test to verify API connectivity
        # It doesn't test the quality of responses
        result = self.chatbot.process_query("Who is Donald Trump?")
        self.assertEqual(result["status"], "success")
        self.assertIsNotNone(result["response"])
        self.assertTrue(len(result["response"]) > 0)

if __name__ == "__main__":
    unittest.main()