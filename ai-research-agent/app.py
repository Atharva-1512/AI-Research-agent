import streamlit as st
import os
from dotenv import load_dotenv
import time
from agent.research_agent import run_research
from utils.report_generator import generate_markdown_report

# Load env variables
load_dotenv()

st.set_page_config(page_title="AI Research Agent", layout="wide")

def main():
    st.title("AI Research Agent 🕵️‍♂️")
    st.subheader("Autonomous web research & report generation")
    
    # Sidebar
    with st.sidebar:
        st.header("Settings & Status")
        gemini_key = os.getenv("GEMINI_API_KEY")
        tavily_key = os.getenv("TAVILY_API_KEY")
        
        has_gemini = bool(gemini_key and gemini_key != "your_key_here")
        has_tavily = bool(tavily_key and tavily_key != "your_key_here")
        
        st.markdown(f"**Gemini API:** {'🟢 Ready' if has_gemini else '🔴 Missing'}")
        st.markdown(f"**Tavily API:** {'🟢 Ready' if has_tavily else '🔴 Missing'}")
        
        if not (has_gemini and has_tavily):
            st.warning("Please configure your API keys in the .env file to use the agent.")
            
        st.divider()
        st.markdown("### Session Stats")
        sources_searched = st.empty()
        time_taken = st.empty()
        sources_searched.markdown("**Sources searched:** 0")
        time_taken.markdown("**Time taken:** 0s")
    
    # Main UI
    topic = st.text_input("Enter your research topic", placeholder="e.g. Latest developments in quantum computing 2025")
    
    depth = st.radio("Select Research Depth", ["Quick", "Standard", "Deep"], index=0, horizontal=True)
    depth_help = {"Quick": "5 sources", "Standard": "10 sources", "Deep": "15 sources"}
    st.caption(f"Targeting approximately {depth_help[depth]}.")
    
    if st.button("Run Research", type="primary"):
        if not topic:
            st.error("Please enter a research topic.")
            return
        if not (has_gemini and has_tavily):
            st.error("Missing API keys. Please check your .env file.")
            return
            
        st.info("Agent is running. Check the live log below.")
        
        start_time = time.time()
        
        expander = st.expander("Live Agent Activity", expanded=True)
        log_container = expander.empty()
        
        with st.spinner("Researching..."):
            final_answer, notes, urls, logs = run_research(topic, depth, log_container)
            
            st.success("Research completed! Generating report...")
            
            report_markdown = generate_markdown_report(topic, notes, urls)
            
        end_time = time.time()
        
        # Update sidebar
        sources_searched.markdown(f"**Sources searched:** {len(urls)}")
        time_taken.markdown(f"**Time taken:** {int(end_time - start_time)}s")
        
        # Display Tabs
        tab1, tab2, tab3 = st.tabs(["Report", "Sources", "Agent Log"])
        
        with tab1:
            st.markdown(report_markdown)
            st.download_button(
                label="Download Report as .md",
                data=report_markdown,
                file_name=f"research_report_{topic.replace(' ', '_')}.md",
                mime="text/markdown"
            )
            
        with tab2:
            st.markdown("### Visited URLs")
            if not urls:
                st.info("No URLs were visited.")
            for i, url in enumerate(urls):
                st.markdown(f"{i+1}. [{url}]({url})")
                
        with tab3:
            st.markdown("### Agent Activity Log")
            st.markdown("\\n\\n".join(logs))

if __name__ == "__main__":
    main()
