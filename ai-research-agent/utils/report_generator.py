import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate

def generate_markdown_report(topic: str, notes: list, urls: list) -> str:
    if not notes:
        return "# No Notes Found\nThe agent did not collect any notes."
        
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        google_api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0
    )
    
    prompt = PromptTemplate.from_template("""You are an expert report writer.
Given the following research notes and visited URLs, generate a clean, professional markdown report about the topic: {topic}.

Your report must strictly include:
1. Title and date
2. Executive summary (3-4 sentences)
3. Key findings (bullet points grouped by theme)
4. Detailed sections with subheadings based on the notes
5. References section with all URLs cited as [1], [2], etc.

Research Notes:
{notes}

Visited URLs:
{urls}

Output ONLY the markdown report. Do not include any conversational filler.
""")

    formatted_notes = "\\n".join([f"- {note}" for note in notes])
    formatted_urls = "\\n".join([f"[{i+1}] {url}" for i, url in enumerate(urls)])
    
    try:
        response = llm.invoke(prompt.format(topic=topic, notes=formatted_notes, urls=formatted_urls))
        return response.content
    except Exception as e:
        return f"# Error generating report\n\n{str(e)}"
