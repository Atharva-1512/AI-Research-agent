import os
import requests
from bs4 import BeautifulSoup
from langchain.tools import tool

# Global variables to act as a session state
research_notes = []
visited_urls = []

def clear_session_data():
    global research_notes, visited_urls
    research_notes.clear()
    visited_urls.clear()

def get_session_data():
    return research_notes, visited_urls

@tool
def web_search_tool(query: str) -> str:
    """Searches the web for a given query and returns top 5 results with title, url, and snippet."""
    try:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            return "TAVILY_API_KEY is missing."
            
        # Call Tavily API via requests
        headers = {"Content-Type": "application/json"}
        data = {
            "api_key": api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": 5
        }
        
        response = requests.post("https://api.tavily.com/search", json=data, headers=headers, timeout=10)
        response.raise_for_status()
        
        results = response.json().get("results", [])
        if not results:
            return "No results found. Try a broader query."
        
        formatted_results = []
        for r in results:
            formatted_results.append(f"Title: {r.get('title', 'No Title')}\nURL: {r.get('url', 'No URL')}\nSnippet: {r.get('content', 'No Content')}")
        return "\n\n".join(formatted_results)
    except Exception as e:
        return f"Error performing web search: {str(e)}"

@tool
def scrape_page_tool(url: str) -> str:
    """Fetches a URL and extracts clean readable text from the page."""
    global visited_urls
    if url not in visited_urls:
        visited_urls.append(url)
        
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, "html.parser")
        
        # Strip nav, footer, scripts, styles
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.decompose()
            
        text = soup.get_text(separator=' ', strip=True)
        # Return first 3000 characters
        return text[:3000]
    except Exception as e:
        return f"Error scraping {url}: {str(e)}"

@tool
def note_taker_tool(note: str) -> str:
    """Takes a structured note based on web findings and saves it for the final report."""
    global research_notes
    research_notes.append(note)
    return "Note successfully saved."
