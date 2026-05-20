# AI Research Agent

An autonomous AI agent that takes a research topic, searches the web, reads pages, takes structured notes, and outputs a polished markdown research report with citations.

## Features
- **Autonomous Research Loop**: Uses LangChain and Gemini to autonomously search and scrape the web until it has sufficient notes.
- **Real-Time Streaming**: Watch the agent's thought process and actions live in the Streamlit UI.
- **Configurable Depth**: Choose between Quick, Standard, and Deep research modes.
- **Automated Report Generation**: Synthesizes notes and sources into a clean markdown report.

## Tech Stack
- Python 3.11+
- LangChain
- Gemini via Google GenAI
- Tavily API
- BeautifulSoup4
- Streamlit

## Setup Instructions

1. **Clone the repository** (or download the source):
   ```bash
   git clone <repo-url>
   cd ai-research-agent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Keys**:
   Copy `.env.example` to `.env` and add your API keys:
   ```bash
   cp .env.example .env
   ```
   Add your Gemini and Tavily API keys to the `.env` file.

4. **Run the Streamlit App**:
   ```bash
   streamlit run app.py
   ```

## Usage
1. Open the web interface (default: http://localhost:8501).
2. Enter a research topic like "Latest developments in quantum computing 2025".
3. Select your desired research depth (Quick, Standard, Deep).
4. Click "Run Research" and watch the agent's live progress.
5. View and download your completed markdown report!

## How it works
The AI Research Agent uses a ReAct (Reasoning and Acting) loop. It is given a system prompt and access to three tools: web search, page scraping, and note-taking. 
1. It starts by **searching** the web for the provided topic.
2. It chooses the most relevant URLs and **scrapes** their content.
3. It reads the content and uses the note-taking tool to **accumulate findings**.
4. This process repeats based on the requested depth. 
5. Finally, a separate LLM call formats all the accumulated notes and cited URLs into a beautifully structured **markdown report**.

*Add a demo GIF here*
