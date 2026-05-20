import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from agent.tools import web_search_tool, scrape_page_tool, note_taker_tool, get_session_data, clear_session_data
from langchain_core.callbacks import BaseCallbackHandler

class StreamlitCallbackHandler(BaseCallbackHandler):
    def __init__(self, st_container):
        self.st_container = st_container
        self.logs = []

    def on_tool_start(self, serialized, input_str, **kwargs):
        tool_name = serialized.get("name", "Tool")
        msg = f"🛠️ **Using tool:** {tool_name}\\n**Input:** {input_str}"
        self.logs.append(msg)
        self.st_container.markdown("\\n\\n".join(self.logs))

    def on_tool_end(self, output, **kwargs):
        msg = f"✅ **Result:** {str(output)[:200]}..."
        self.logs.append(msg)
        self.st_container.markdown("\\n\\n".join(self.logs))

    def on_agent_action(self, action, **kwargs):
        msg = f"🤔 **Thought:** {action.log}"
        self.logs.append(msg)
        self.st_container.markdown("\\n\\n".join(self.logs))


def run_research(topic: str, depth: str, st_container=None):
    clear_session_data()
    
    # Setup LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash", 
        google_api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.2
    )
    
    tools = [web_search_tool, scrape_page_tool, note_taker_tool]
    
    depth_mapping = {
        "Quick": 5,
        "Standard": 10,
        "Deep": 15
    }
    
    system_prompt = f"""You are an autonomous AI research agent.
Your goal is to perform comprehensive research on the provided topic.

You must follow these steps:
1. Search the web for the topic using web_search_tool.
2. Pick the most relevant URLs (aiming to process around the required number of sources based on depth).
3. Scrape each URL to read its content using scrape_page_tool.
4. Take detailed structured notes after reading each page using the note_taker_tool.
5. Repeat search and scraping if you need more depth.
6. When you are confident you have collected enough notes, provide a Final Answer indicating that research is complete.

Topic: {topic}
Target Sources: {depth_mapping.get(depth, 5)}
"""
    
    agent = create_react_agent(llm, tools, state_modifier=system_prompt)
    
    callbacks = []
    if st_container:
        callbacks.append(StreamlitCallbackHandler(st_container))
        
    try:
        result = agent.invoke(
            {"messages": [("user", f"Start researching: {topic}")]},
            config={"callbacks": callbacks, "recursion_limit": 30}
        )
        final_output = result["messages"][-1].content
    except Exception as e:
        final_output = f"Agent stopped due to error: {str(e)}"
        
    notes, urls = get_session_data()
    return final_output, notes, urls, callbacks[0].logs if callbacks else []
