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


def format_references_for_groq(docs: List[Dict]) -> str:
    """
    Format retrieved documents into a reference string specifically for Groq LLM.
    This formats references in a more detailed way with proper citation format.
    
    Args:
        docs: list of dicts with keys: text, source, year, type, url (optional), author (optional)
    
    Returns:
        formatted_context: combined text with references section at the end
    """
    # Extract text content from documents
    content_texts = [d['text'] for d in docs]
    combined_content = "\n\n".join(content_texts)
    
    # Build references section
    references = []
    for i, d in enumerate(docs):
        ref_type = d.get('type', 'article').lower()
        source = d.get('source', 'Unknown Source')
        year = d.get('year', 'n.d.')
        url = d.get('url', '')
        author = d.get('author', source)
        title = d.get('title', 'Untitled')
        
        if ref_type == 'book':
            publisher = d.get('publisher', 'Unknown Publisher')
            references.append(f"{i+1}. {author} ({year}). {title}. {publisher}.")
        elif ref_type == 'academic':
            journal = d.get('journal', 'Unknown Journal')
            volume = d.get('volume', '')
            issue = d.get('issue', '')
            pages = d.get('pages', '')
            vol_info = f", {volume}({issue})" if volume and issue else ""
            page_info = f", {pages}" if pages else ""
            references.append(f"{i+1}. {author} ({year}). \"{title}\". {journal}{vol_info}{page_info}.")
        else:  # web article, report, etc.
            url_text = f" Retrieved from: {url}" if url else ""
            references.append(f"{i+1}. {author} ({year}). \"{title}\", {source}.{url_text}")
    
    # Format the final output
    references_section = "\n\nReferences:\n" + "\n".join(references)
    return combined_content + references_section


# Example usage
if __name__ == "__main__":
    # Sample documents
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
        },
        {
            "text": "India imposed retaliatory tariffs on 28 US products in June 2019.",
            "source": "The Hindu",
            "year": "2019",
            "type": "news",
            "title": "India Imposes Retaliatory Tariffs on US Goods",
            "url": "https://www.thehindu.com/business/Economy/india-imposes-tariffs-on-us/article"
        }
    ]
    
    # Format using the simple method
    simple_format = format_references(sample_docs)
    print("Simple Format:")
    print(simple_format)
    print("\n" + "-"*50 + "\n")
    
    # Format using the Groq-specific method
    groq_format = format_references_for_groq(sample_docs)
    print("Groq Format:")
    print(groq_format)