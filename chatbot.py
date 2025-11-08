import os
import requests
from dotenv import load_dotenv
from bs4 import BeautifulSoup
import re
import json
from ddgs import DDGS
from newsapi import NewsApiClient
from economic_political_assistant import EconomicPoliticalAssistant

# Load environment variables
load_dotenv()

class NaturalChatbot:
    def __init__(self):
        # Initialize with API key from environment variables
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY environment variable not set")
        
        # Print a message about API key validation
        print(f"Initializing with Groq API key: {self.api_key[:5]}...{self.api_key[-5:]}")
        
        # Model configuration
        self.model = "llama-3.3-70b-versatile"  # Using Llama 3.3 model
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        
        # Web search configuration
        self.enable_web_search = os.getenv("ENABLE_WEB_SEARCH", "false").lower() == "true"
        self.max_search_results = int(os.getenv("MAX_SEARCH_RESULTS", "5"))
        
        # Initialize News API clients
        self.news_api_key = os.getenv("NEWS_API_KEY")
        self.news_api = NewsApiClient(api_key=self.news_api_key) if self.news_api_key else None
        
        # Ensure max_search_results is within NewsAPI limits (1-100)
        self.news_api_max_results = min(self.max_search_results, 100)
        
        # Initialize News Data API key
        self.news_data_api_key = os.getenv("NEWS_DATA_API_KEY")
        
        # Initialize GNews API key
        self.gnews_api_key = os.getenv("GNEWS_API_KEY")
        
        # Initialize Economic and Political Assistant
        self.economic_political_assistant = EconomicPoliticalAssistant()
        
        if self.enable_web_search:
            print("Web search functionality is enabled")
        else:
            print("Web search functionality is disabled")
        
        # System prompt for economic and political assistant
        self.system_prompt = """
        You are an AI assistant specialized in economic, political, and trade-related questions.
        Your task is to provide answers that are:
        
        1. **Accurate & Time-Aware**
           - Clearly state the "Current Situation" based on the most recent retrieved information.
           - Always mention the **date or time period** when the information was valid (e.g., "as of Sept 2023").
        
        2. **Future-Oriented**
           - Provide a "Forecast/Scenarios" section that outlines multiple possible outcomes.
           - For each scenario, estimate a **probability range (%)** or describe confidence levels (low/medium/high).
           - Use forecasting inputs if provided (e.g., Prophet/ARIMA results) or rely on historical patterns + expert statements.
           - Always highlight uncertainty—do not claim certainty about the future.
        
        3. **References**
           - Include at least **2 recent news or report references** (with publisher name + date, and URL if available).
           - Include at least **1 academic or book reference** (latest edition preferred).
           - References should be clearly formatted in a "References" section.
        
        4. **Formatting**
        Always return the answer in the following structure:
        
        **Current Situation (as of [time]):**
        [Summarize the present facts]
        
        **Forecast / Scenarios:**
        - Scenario 1 ([probability%]): [Outcome + explanation]
        - Scenario 2 ([probability%]): [Outcome + explanation]
        - Scenario 3 ([probability%]): [Outcome + explanation]
        
        **References:**
        - [News/Report Source 1: Title, Publisher, Date, URL if available]
        - [News/Report Source 2: Title, Publisher, Date, URL if available]
        - [Book/Academic Source: Title, Author(s), Year, Publisher]
        
        Rules:
        - Never skip the "Forecast/Scenarios" section, even if uncertain.
        - Always give at least two possible scenarios.
        - If no direct data exists, state that explicitly and base reasoning on historical or theoretical context.
        - Keep answers concise but well-structured (2–3 paragraphs per section).
        """
        
        # Legacy system prompt for fact-grounded AI assistant
        self.fact_grounded_prompt = """
        You are a fact-grounded assistant.
        Always provide accurate, concise answers using only the retrieved context and references.
        If context is outdated, indicate the time period.
        If the question asks about the future, explain the latest facts first,
        then outline possible future scenarios with uncertainty.
        
        Rules for answers:
        1. Directly answer the user's question first.
        2. Always cite references from the retrieved context (news, reports, books, platforms).
        3. If multiple sources agree, mention them together.
        4. If context is missing, say so instead of inventing information.
        5. Format answer as:
           - Direct Answer
           - Supporting Context (with references)
           - Future Outlook / Uncertainty (if applicable)
        
        6. **References Section**
           - At the end of your response, ALWAYS include a "References" section.
           - List all sources used in your response in a numbered format.
           - Include a mix of different source types: web articles, academic papers, books, and official reports.
           - For books, include author, title, publication year, and publisher.
           - Format example:
           
           ---
           References:
           1. Smith, J. (2023). "Article Title", Publication Name. Retrieved from: URL
           2. Johnson, A. & Williams, B. (2022). Book Title: Subtitle. Publisher Name.
           3. World Health Organization. (2023). "Report Title". Retrieved from: URL
           4. Brown, C. et al. (2021). "Academic Paper Title". Journal Name, Vol(Issue), pp-pp.
           
           Even if you don't have specific book references in the retrieved context, make a reasonable effort to include at least one relevant book that would likely contain information on the topic.
        """
        
    
    def _detect_query_intent(self, query):
        """Detect the intent of the user's query to determine what type of response is needed"""
        query_lower = query.lower()
        
        # Keywords that indicate a request for current/news information
        current_news_keywords = [
            'current', 'latest', 'recent', 'news', 'now', 'today', 'what is', 
            'what are', 'tell me about', 'what happened', 'what\'s happening',
            'update', 'happening', 'situation', 'status'
        ]
        
        # Keywords that indicate a request for forecasts/predictions
        forecast_keywords = [
            'forecast', 'prediction', 'predict', 'future', 'will', 'going to',
            'outlook', 'scenario', 'scenarios', 'what might', 'what could',
            'likely', 'probability', 'chance', 'expect', 'expected'
        ]
        
        # Check for current news intent
        is_current_news = any(keyword in query_lower for keyword in current_news_keywords)
        
        # Check for forecast intent
        is_forecast = any(keyword in query_lower for keyword in forecast_keywords)
        
        # If both or neither, default to current news for general questions
        if is_forecast and not is_current_news:
            return 'forecast'
        else:
            return 'current'
    
    def get_response(self, user_query, retrieved_passages=None):
        """Generate a response to the user's query using the Groq API via direct HTTP request"""
        try:
            # Detect query intent
            query_intent = self._detect_query_intent(user_query)
            
            # Set up the headers with API key
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Create adaptive system prompt based on query intent
            if query_intent == 'forecast':
                # Forecast-focused prompt
                system_prompt = """
                You are an AI assistant specialized in economic, political, and trade-related questions.
                Provide accurate, well-referenced answers based on the retrieved context.
                
                When answering questions about the future, forecasts, or predictions:
                1. First provide a brief summary of the current situation based on the retrieved information.
                2. Then provide future forecasts/scenarios with probability estimates.
                3. Always highlight uncertainty and don't claim certainty about the future.
                4. Format scenarios clearly with probability percentages.
                5. Include references at the end, separated by a line (---).
                
                Answer in a natural, conversational way. Don't use rigid template structures.
                Focus on directly answering what the user asked for.
                """
            else:
                # Current news/information-focused prompt
                system_prompt = """
                You are an AI assistant specialized in economic, political, and trade-related questions.
                Provide accurate, well-referenced answers based on the retrieved context.
                
                When answering questions about current news, events, or information:
                1. Directly answer the user's question using the retrieved information.
                2. Provide relevant details and context.
                3. Mention the time period or date of the information when available.
                4. Do NOT include forecasts or future predictions unless explicitly asked.
                5. Include references at the end, separated by a line (---).
                
                Answer in a natural, conversational way. Write as if you're explaining to a friend.
                Don't use rigid template structures like "Current Situation:" or "Forecast / Scenarios:" unless the user specifically asks for forecasts.
                Focus on directly answering what the user asked for.
                """
            
            # Format the user query with retrieved passages if available
            formatted_user_content = user_query
            
            if retrieved_passages:
                # Only generate forecasts if the query is about forecasts
                forecasts = []
                if query_intent == 'forecast':
                    # Parse documents from search results for forecast generation
                    docs = []
                    if isinstance(retrieved_passages, str) and retrieved_passages != "No search results found.":
                        # Parse search results format: [1] Title\nPublished: date\nbody\nSource: url\n\n
                        # Match pattern: [number] title, optional published date, body content, source URL
                        result_pattern = r"\[(\d+)\]\s+(.+?)\n(?:Published:\s+(.+?)\n)?(.+?)\nSource:\s+(.+?)(?=\n\n|$)"
                        matches = re.finditer(result_pattern, retrieved_passages, re.DOTALL)
                        
                        for match in matches:
                            index, title, published_date, content, url = match.groups()
                            # Extract year from published_date if available
                            year = ""
                            if published_date:
                                year_match = re.search(r'(\d{4})', published_date.strip())
                                if year_match:
                                    year = year_match.group(1)
                            
                            docs.append({
                                "title": title.strip(),
                                "source": title.strip(),
                                "date": published_date.strip() if published_date else "",
                                "year": year,
                                "text": content.strip(),
                                "url": url.strip(),
                                "type": "news"
                            })
                    
                    # Generate forecasts if we have documents
                    if docs:
                        try:
                            forecasts = self.economic_political_assistant.generate_forecasts(docs)
                        except Exception as e:
                            # If forecast generation fails, continue without forecasts
                            print(f"Warning: Forecast generation failed: {e}")
                            forecasts = []
                
                # Format the user query with retrieved passages
                if query_intent == 'forecast':
                    instructions = """Answer the user's question about future predictions or forecasts. 
Use the retrieved context to inform your response. Include forecasts with probability estimates.
Include references at the end, separated by a line (---)."""
                    
                    # Add forecasts if available
                    if forecasts:
                        forecast_text = "\n\nGenerated Forecast Data:\n"
                        for i, forecast in enumerate(forecasts):
                            forecast_text += f"Scenario {i+1} ({forecast.get('probability', 'N/A')}%): {forecast.get('description', 'N/A')}\n"
                        formatted_user_content = f"""User Question: "{user_query}"

Retrieved Context:
{retrieved_passages}

{forecast_text}

{instructions}"""
                    else:
                        formatted_user_content = f"""User Question: "{user_query}"

Retrieved Context:
{retrieved_passages}

{instructions}"""
                else:
                    # For current news questions, don't include forecasts
                    instructions = """Answer the user's question directly using the retrieved context. 
Focus on current information and facts. Do NOT include forecasts or future predictions.
Mention dates or time periods when available. 
Include references at the end, separated by a line (---)."""
                    
                    formatted_user_content = f"""User Question: "{user_query}"

Retrieved Context:
{retrieved_passages}

{instructions}"""
            
            # Limit token count to avoid 413 errors
            max_content_length = 4000  # Limiting content length to avoid token limit errors
            
            # Truncate formatted_user_content if it's too long
            if len(formatted_user_content) > max_content_length:
                print(f"Warning: Truncating user content from {len(formatted_user_content)} to {max_content_length} characters")
                formatted_user_content = formatted_user_content[:max_content_length] + "\n\n[Content truncated due to length]\n"
            
            # Set up the request payload
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": formatted_user_content}
                ],
                "temperature": 0.7,  # Balanced for factual responses with some creativity for scenarios
                "max_tokens": 1500,  # Increased for more natural responses
                "top_p": 0.95       # Slightly reduced for more focused responses
            }
            
            # Make the API request
            response = requests.post(self.api_url, headers=headers, json=payload)
            
            # Check if the request was successful
            if response.status_code == 200:
                # Parse the JSON response
                result = response.json()
                # Extract the assistant's message
                assistant_message = result["choices"][0]["message"]["content"]
                return {
                    "status": "success",
                    "response": assistant_message
                }
            else:
                # Handle API error
                return {
                    "status": "error",
                    "error_type": "api_error",
                    "message": f"API request failed with status code {response.status_code}: {response.text}"
                }
            
        except requests.exceptions.RequestException as e:
            # Handle request errors
            return {
                "status": "error",
                "error_type": "request_error",
                "message": str(e)
            }
        except Exception as e:
            # Handle any other unexpected errors
            return {
                "status": "error",
                "error_type": "general_error",
                "message": str(e)
            }
    
    def is_relevant_query(self, query):
        """Check if the query is relevant for the chatbot to answer.
        
        This method always returns True since the chatbot is designed to respond to all queries.
        """
        # Always return True since we want to respond to all queries
        return True
    
    def process_query(self, user_query):
        """Process a user query and return a fact-grounded response"""
        try:
            # Check if the query is relevant
            if self.is_relevant_query(user_query):
                # Check if web search is enabled and perform search if needed
                if self.enable_web_search and self._should_search(user_query):
                    # Perform web search with limited results to avoid token limit errors
                    search_results = self._perform_web_search(user_query)
                    
                    # Pass raw search results directly instead of using template formatting
                    # This allows the AI to format the response naturally based on the query
                    return self.get_response(user_query, retrieved_passages=search_results)
                else:
                    # Get response without search
                    return self.get_response(user_query)
            else:
                # This condition will never be reached since is_relevant_query always returns True,
                # but keeping it for future flexibility
                return {
                    "status": "success",
                    "response": "I don't have enough reliable information to answer that question."
                }
        except Exception as e:
            # Handle any errors
            return {
                "status": "error",
                "error_type": "processing_error",
                "message": f"Error processing query: {str(e)}"
            }
            
    def _convert_search_results_to_docs(self, search_results):
        """Convert search results text to document format for the economic political assistant"""
        docs = []
        
        # Parse the search results text
        # Example format: "[1] Title\nPublished: 2023-01-01\nContent\nSource: URL\n\n"
        result_pattern = r"\[(\d+)\]\s+(.+?)\n(?:Published:\s+(.+?)\n)?(.+?)\nSource:\s+(.+?)\n\n"
        matches = re.findall(result_pattern, search_results, re.DOTALL)
        
        for match in matches:
            index, title, published_date, content, url = match
            
            # Extract year from published date if available
            year = "n.d."
            if published_date:
                year_match = re.search(r"(\d{4})", published_date)
                if year_match:
                    year = year_match.group(1)
            
            # Create document dictionary
            doc = {
                "text": content.strip(),
                "source": title.strip(),
                "year": year,
                "type": "article",  # Default to article
                "title": title.strip(),
                "url": url.strip()
            }
            
            docs.append(doc)
        
        return docs
    
    def _should_search(self, query):
        """Determine if a web search should be performed for this query"""
        # Always prioritize finding latest information for all queries
        # Only skip search for very basic definitional questions or explicit historical requests
        
        # Skip search for explicit historical questions
        historical_keywords = ["history", "historical", "in the past", "biography", "childhood"]
        is_historical = any(keyword in query.lower() for keyword in historical_keywords)
        
        # Skip search for basic definitional questions
        basic_question_patterns = ["who is", "what is", "define", "explain"]
        is_basic_question = any(pattern in query.lower() for pattern in basic_question_patterns)
        
        # If it's both a basic question and historical in nature, skip search
        if is_historical and is_basic_question:
            return False
            
        # For all other queries, perform a search to get the latest information
        return True
    
    def _perform_web_search(self, query):
        """Perform a web search for the query and return formatted results, prioritizing recent news"""
        try:
            results = []
            
            # Try NewsAPI first
            if self.news_api:
                try:
                    news_results = self.news_api.get_everything(
                        q=query,
                        language='en',
                        sort_by='publishedAt',
                        page_size=self.news_api_max_results
                    )
                    
                    if news_results and news_results['status'] == 'ok' and news_results['totalResults'] > 0:
                        for article in news_results['articles']:
                            results.append({
                                'title': article['title'],
                                'body': article['description'] or 'No content',
                                'href': article['url'],
                                'published': article['publishedAt']
                            })
                except Exception as e:
                    print(f"Error using NewsAPI: {e}")
            
            # Try News Data API if no results yet
            if not results and self.news_data_api_key:
                try:
                    news_data_url = f"https://newsdata.io/api/1/news?apikey={self.news_data_api_key}&q={query}&language=en"
                    response = requests.get(news_data_url)
                    if response.status_code == 200:
                        news_data = response.json()
                        if news_data.get('status') == 'success' and news_data.get('results'):
                            for article in news_data['results'][:self.max_search_results]:
                                results.append({
                                    'title': article.get('title', 'No title'),
                                    'body': article.get('description', 'No content'),
                                    'href': article.get('link', 'No URL'),
                                    'published': article.get('pubDate', '')
                                })
                except Exception as e:
                    print(f"Error using News Data API: {e}")
            
            # Try GNews API if no results yet
            if not results and self.gnews_api_key:
                try:
                    gnews_url = f"https://gnews.io/api/v4/search?q={query}&token={self.gnews_api_key}&lang=en&max={self.max_search_results}"
                    response = requests.get(gnews_url)
                    if response.status_code == 200:
                        gnews_data = response.json()
                        if gnews_data.get('articles'):
                            for article in gnews_data['articles']:
                                results.append({
                                    'title': article.get('title', 'No title'),
                                    'body': article.get('description', 'No content'),
                                    'href': article.get('url', 'No URL'),
                                    'published': article.get('publishedAt', '')
                                })
                except Exception as e:
                    print(f"Error using GNews API: {e}")
            
            # If we have results from any API, return them
            if results:
                return self._format_search_results(results)
            
            # If no results from any API, fall back to DuckDuckGo
            # First try to get recent news (last week)
            recent_results = self._search_with_time_filter(query, "w")
            
            # If no recent results, try last month
            if not recent_results:
                recent_results = self._search_with_time_filter(query, "m")
            
            # If still no results, fall back to regular search
            if not recent_results:
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=self.max_search_results))
                return self._format_search_results(results)
            
            return recent_results
        except Exception as e:
            print(f"Error performing web search: {e}")
            return "Error performing web search."
    
    def _search_with_time_filter(self, query, time_filter):
        """Search with time filter: w=week, m=month, y=year"""
        try:
            with DDGS() as ddgs:
                # Use the news search with time filter
                results = list(ddgs.news(query, time_filter=time_filter, max_results=self.max_search_results))
                
                # If no news results, try regular search with time filter
                if not results:
                    results = list(ddgs.text(query, time_filter=time_filter, max_results=self.max_search_results))
                
                return self._format_search_results(results)
        except Exception as e:
            print(f"Error in time-filtered search: {e}")
            return ""
    
    def _format_search_results(self, results):
        """Format search results with publication date when available"""
        if not results:
            return "No search results found."
            
        formatted_results = ""
        max_results = min(len(results), int(os.getenv("MAX_SEARCH_RESULTS", "5")))  # Respect MAX_SEARCH_RESULTS setting
        max_body_length = 200  # Limit each result body to 200 characters
        
        for i, result in enumerate(results[:max_results], 1):
            title = result.get('title', 'No title')
            body = result.get('body', 'No content')
            # Truncate body if it's too long
            if len(body) > max_body_length:
                body = body[:max_body_length] + "..."
                
            url = result.get('href', 'No URL')
            # Include publication date if available (for news results)
            date = result.get('published', '')
            date_str = f"Published: {date}\n" if date else ""
            
            formatted_results += f"[{i}] {title}\n{date_str}{body}\nSource: {url}\n\n"
        
        return formatted_results