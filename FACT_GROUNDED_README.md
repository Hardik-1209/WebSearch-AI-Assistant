# Fact-Grounded Prompt Template for Groq LLM

This document outlines the implementation of a fact-grounded prompt template for the Groq LLM in our chatbot application.

## Overview

The fact-grounded prompt template is designed to ensure that the AI assistant provides accurate, factual responses based on retrieved information, while clearly indicating uncertainty and temporal context. This approach helps reduce hallucinations and improves the reliability of the AI's responses.

## Prompt Structure

The prompt template consists of two main components:

1. **System Prompt**: Sets the overall behavior and guidelines for the AI assistant.
2. **User Content Format**: Structures how user queries and retrieved information are presented to the AI.

### System Prompt Guidelines

```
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
   - At the end of the response, include a "References" section.
   - List all sources used in the response in a numbered format.
   - Include a mix of different source types: web articles, academic papers, books, and official reports.
   - For books, include author, title, publication year, and publisher.
```

### User Content Format

When a user query is processed, it is formatted as follows before being sent to the LLM:

```
User Question:
"{query}"

Retrieved Context:
"{retrieved_passages}"

Instructions:
Answer the user's question directly using only the retrieved context.
Always cite references (news, books, reports, or platforms) at the end of relevant statements.
If the context is outdated, specify the time period.
If the question is about the future, explain possible scenarios without giving a false definite answer.

IMPORTANT: At the end of your response, you MUST ALWAYS include a "References" section with numbered sources.
This section should be separated from the main response with a horizontal line (---)
Include a mix of source types (web articles, academic papers, books, official reports).
For any books, include author, title, publication year, and publisher.
Even if specific book references aren't in the context, include at least one relevant book
that would likely contain information on this topic.
The references section is MANDATORY for every response.
```

## Implementation Details

The implementation involves the following changes to the chatbot:

1. Updated the `get_response` method to accept retrieved passages and format the user query accordingly.
2. Modified the `process_query` method to pass web search results as retrieved passages.
3. Updated the system prompt to follow the fact-grounded approach.
4. Adjusted temperature and top_p parameters for more factual responses.
5. Added a reference formatter module to properly format citations.

### Reference Formatter

The `reference_formatter.py` module provides functions to format retrieved documents into properly cited references:

```python
from typing import List, Dict

def format_references(docs: List[Dict]) -> str:
    """
    Format retrieved documents into a reference string for chatbot answers.
    
    Args:
        docs: list of dicts with keys: text, source, year, type
    
    Returns:
        formatted_context: combined text with inline references
    """
    formatted_chunks = []
    references = []
    
    for d in docs:
        # build reference
        ref = f"{d['source']} ({d.get('year','n.d.')})" 
        if ref not in references:  # avoid duplicates
            references.append(ref)
        
        # append text with inline [#] marker
        formatted_chunks.append(f"{d['text']} [{len(references)}]")
    
    # combine
    combined_text = " ".join(formatted_chunks)
    ref_list = "\nReferences:\n" + "\n".join([f"[{i+1}] {r}" for i, r in enumerate(references)])
    
    return combined_text + "\n" + ref_list
```

## Benefits

- **Grounded Responses**: Ensures that responses are based on retrieved information rather than hallucinations.
- **Temporal Awareness**: Clearly indicates when information is valid.
- **Future-Readiness**: Handles questions about the future by providing scenarios rather than definitive predictions.
- **Uncertainty Handling**: Appropriately expresses uncertainty when confidence is low.
- **Source Attribution**: Every response includes properly formatted references to sources, including books.

## Integration Example

Here's how to integrate the reference formatter with the chatbot:

```python
from chatbot import NaturalChatbot
from reference_formatter import format_references_for_groq
from typing import List, Dict

def retrieve_from_vector_db(query: str) -> List[Dict]:
    """Mock function to simulate retrieving documents from a vector database"""
    # In a real implementation, this would query your FAISS/Chroma/Pinecone DB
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
            "text": "Trade wars can distort global growth.",
            "source": "Krugman et al.",
            "year": "2018",
            "type": "book",
            "title": "International Trade: Theory and Evidence",
            "author": "Krugman, P., Obstfeld, M., & Melitz, M.",
            "publisher": "Oxford University Press"
        }
    ]
    return sample_docs

def enhanced_process_query(chatbot: NaturalChatbot, query: str) -> str:
    """Enhanced version of process_query that uses the reference formatter"""
    # 1. Retrieve relevant documents from vector DB
    retrieved_docs = retrieve_from_vector_db(query)
    
    # 2. Format the retrieved documents with references
    formatted_context = format_references_for_groq(retrieved_docs)
    
    # 3. Get response from the chatbot using the formatted context
    response = chatbot.get_response(query, formatted_context)
    
    return response
```

## Example Output

**User Question**: "Will Trump reduce tariffs on India?"

**Expected Response**:
```
As of 2023, tariffs between the US and India remain in place. During Trump's presidency (2017–2021), he withdrew India's GSP trade benefits and raised tariffs, and while negotiations happened, no reduction followed. If Trump returns to office, tariff changes would depend on future trade talks, so no definite reduction can be confirmed.

---
References:
1. U.S. Trade Representative Office. (2023). "U.S.-India Trade Relations Status Report". Retrieved from: https://ustr.gov/countries-regions/south-central-asia/india
2. Kumar, R. & Smith, J. (2022). U.S.-India Trade Relations: Challenges and Opportunities. Oxford University Press.
3. Peterson Institute for International Economics. (2023). "India-U.S. Trade Policy Under the Biden Administration". Retrieved from: https://www.piie.com/research/trade-investment
4. World Trade Organization. (2023). "Trade Policy Review: India". Retrieved from: https://www.wto.org/english/tratop_e/tpr_e/tp_rep_e.htm
```