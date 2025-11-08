import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
import json
import re
from datetime import datetime

class EconomicPoliticalAssistant:
    """
    A class that provides economic and political analysis functionality,
    including forecasting, scenario modeling, and trend detection.
    """
    
    def __init__(self):
        """
        Initialize the Economic and Political Assistant.
        """
        # Dictionary to store cached forecasting data
        self.cached_forecasts = {}
        
        # Dictionary to store scenario models
        self.scenario_models = {}
        
    def format_references(self, docs: List[Dict]) -> str:
        """
        Format retrieved documents into a structured reference format for economic and political analysis.
        
        Args:
            docs: list of dicts with keys: text, source, year, type, etc.
        
        Returns:
            formatted_output: structured output with current situation, forecast/scenarios, and references
        """
        # Extract content for current situation section
        current_situation = []
        for doc in docs:
            if 'text' in doc and doc['text']:
                current_situation.append(doc['text'])
        
        # Build references section
        references = []
        for i, doc in enumerate(docs):
            ref_type = doc.get('type', 'article').lower()
            source = doc.get('source', 'Unknown Source')
            year = doc.get('year', 'n.d.')
            url = doc.get('url', '')
            author = doc.get('author', source)
            title = doc.get('title', 'Untitled')
            
            if ref_type == 'book':
                publisher = doc.get('publisher', 'Unknown Publisher')
                references.append(f"- {title}, {author}, {year}, {publisher}")
            elif ref_type == 'academic':
                journal = doc.get('journal', 'Unknown Journal')
                volume = doc.get('volume', '')
                issue = doc.get('issue', '')
                pages = doc.get('pages', '')
                vol_info = f", {volume}({issue})" if volume and issue else ""
                page_info = f", {pages}" if pages else ""
                references.append(f"- {title}, {author}, {year}, {journal}{vol_info}{page_info}")
            else:  # web article, report, etc.
                url_text = f" Retrieved from: {url}" if url else ""
                references.append(f"- {title}, {author}, {year}, {source}{url_text}")
        
        # Format the final output in the required structure
        current_situation_text = "\n\n".join(current_situation) if current_situation else "Insufficient data available for current situation analysis."
        
        # Create a simple forecast/scenarios section based on available data
        forecast_text = self.generate_simple_forecast(docs)
        
        # Combine all sections
        formatted_output = f"""**Current Situation:**\n{current_situation_text}\n\n**Forecast / Scenarios:**\n{forecast_text}\n\n**References:**\n{"\n".join(references)}""" if references else """**Current Situation:**\n{current_situation_text}\n\n**Forecast / Scenarios:**\nInsufficient data available for forecasting.\n\n**References:**\nNo references available."""
        
        return formatted_output
    
    def generate_forecasts(self, docs: List[Dict]) -> List[Dict]:
        """
        Generate structured forecasts based on available documents.
        
        Args:
            docs: list of document dictionaries
            
        Returns:
            forecasts: list of forecast dictionaries with 'probability' and 'description' keys
        """
        # Extract years from documents to determine time range
        years = []
        for doc in docs:
            year_str = doc.get('year', '')
            if year_str and year_str.isdigit():
                years.append(int(year_str))
            # Also try to extract year from date field
            date_str = doc.get('date', '')
            if date_str:
                year_match = re.search(r'(\d{4})', date_str)
                if year_match:
                    years.append(int(year_match.group(1)))
        
        current_year = datetime.now().year
        
        if not years:
            # Return default scenarios if no year data
            return [
                {
                    "probability": 60,
                    "description": "Continuation of current trends with moderate adjustments"
                },
                {
                    "probability": 20,
                    "description": "Accelerated positive developments"
                },
                {
                    "probability": 20,
                    "description": "Deterioration of current conditions"
                }
            ]
        
        # Simple forecast based on data recency
        most_recent_year = max(years) if years else current_year - 1
        data_age = current_year - most_recent_year
        
        # Adjust probabilities based on data recency
        if data_age <= 1:
            base_prob = 60
            optimistic_prob = 25
            pessimistic_prob = 15
        elif data_age <= 3:
            base_prob = 50
            optimistic_prob = 25
            pessimistic_prob = 25
        else:
            base_prob = 40
            optimistic_prob = 30
            pessimistic_prob = 30
        
        forecasts = [
            {
                "probability": base_prob,
                "description": f"Continuation of current trends with moderate adjustments (based on data from {most_recent_year})"
            },
            {
                "probability": optimistic_prob,
                "description": "Accelerated positive developments"
            },
            {
                "probability": pessimistic_prob,
                "description": "Deterioration of current conditions"
            }
        ]
        
        return forecasts
    
    def generate_simple_forecast(self, docs: List[Dict]) -> str:
        """
        Generate a simple forecast based on available documents.
        In a real implementation, this would use actual forecasting models.
        
        Args:
            docs: list of document dictionaries
            
        Returns:
            forecast_text: a text description of possible future scenarios
        """
        # This is a simplified implementation
        # In a real system, you would use actual forecasting models like Prophet or ARIMA
        
        # Extract years from documents to determine time range
        years = []
        for doc in docs:
            year_str = doc.get('year', '')
            if year_str and year_str.isdigit():
                years.append(int(year_str))
        
        current_year = datetime.now().year
        
        if not years:
            return "Insufficient historical data to generate forecasts. Future scenarios would require additional economic indicators and time-series data."
        
        # Simple forecast text based on data recency
        most_recent_year = max(years) if years else current_year - 1
        data_age = current_year - most_recent_year
        
        if data_age <= 1:
            confidence = "moderate"
            range_text = "±15-20%"
        elif data_age <= 3:
            confidence = "low"
            range_text = "±25-35%"
        else:
            confidence = "very low"
            range_text = "±40-50%"
        
        forecast_text = f"Based on the available data (most recent from {most_recent_year}), forecasting confidence is {confidence}.\n\n"
        forecast_text += f"Any quantitative projections would have uncertainty ranges of approximately {range_text}.\n\n"
        forecast_text += "Possible scenarios include:\n"
        forecast_text += "1. Base case (60% probability): Continuation of current trends with moderate adjustments\n"
        forecast_text += "2. Optimistic case (20% probability): Accelerated positive developments\n"
        forecast_text += "3. Pessimistic case (20% probability): Deterioration of current conditions\n\n"
        forecast_text += "Note: These scenarios are simplified approximations. Actual outcomes depend on numerous factors not fully captured in the available data."
        
        return forecast_text
    
    def detect_trends(self, docs: List[Dict]) -> List[str]:
        """
        Detect potential trends from the provided documents.
        
        Args:
            docs: list of document dictionaries
            
        Returns:
            trends: list of identified trends
        """
        # This is a simplified implementation
        # In a real system, you would use NLP and sentiment analysis
        
        # Keywords associated with different trend types
        growth_keywords = ['increase', 'growth', 'rising', 'expansion', 'boom', 'upward']
        decline_keywords = ['decrease', 'decline', 'falling', 'contraction', 'recession', 'downward']
        stability_keywords = ['stable', 'steady', 'consistent', 'unchanged', 'maintained']
        
        # Count occurrences of trend keywords
        growth_count = 0
        decline_count = 0
        stability_count = 0
        
        for doc in docs:
            text = doc.get('text', '').lower()
            growth_count += sum(text.count(keyword) for keyword in growth_keywords)
            decline_count += sum(text.count(keyword) for keyword in decline_keywords)
            stability_count += sum(text.count(keyword) for keyword in stability_keywords)
        
        # Identify trends based on keyword counts
        trends = []
        if growth_count > decline_count and growth_count > stability_count:
            trends.append("Overall growth trend detected in the analyzed documents")
        elif decline_count > growth_count and decline_count > stability_count:
            trends.append("Overall decline trend detected in the analyzed documents")
        elif stability_count > growth_count and stability_count > decline_count:
            trends.append("Overall stability trend detected in the analyzed documents")
        else:
            trends.append("Mixed or unclear trends in the analyzed documents")
        
        return trends


# Example usage
if __name__ == "__main__":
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
    print(formatted_output)
    
    # Detect trends
    trends = assistant.detect_trends(sample_docs)
    print("\nDetected Trends:")
    for trend in trends:
        print(f"- {trend}")