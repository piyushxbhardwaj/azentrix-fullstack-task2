import os
import streamlit as st
from datetime import datetime
from dotenv import load_dotenv
from graph.workflow import create_workflow_graph
from main import save_report

# Load environment variables
load_dotenv()

# App configuration and title
st.set_page_config(
    page_title="ResearchFlow AI - Multi-Agent Research Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    .stButton>button {
        background: linear-gradient(135deg, #4f46e5 0%, #3b82f6 100%);
        color: white;
        border: none;
        padding: 0.6rem 1.8rem;
        border-radius: 8px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
    }
    .status-container {
        padding: 1.5rem;
        border-radius: 12px;
        background-color: #1e293b;
        border: 1px solid #334155;
        margin-bottom: 2rem;
    }
    .agent-header {
        font-weight: bold;
        color: #60a5fa;
        margin-top: 1rem;
    }
    .section-box {
        background-color: #0f172a;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #1e293b;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allowed_html=True)

# Session State Initialization
if "workflow_running" not in st.session_state:
    st.session_state.workflow_running = False
if "results" not in st.session_state:
    st.session_state.results = {}
if "logs" not in st.session_state:
    st.session_state.logs = []
if "report_path" not in st.session_state:
    st.session_state.report_path = ""

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/nolan/96/artificial-intelligence.png", width=70)
    st.title("ResearchFlow AI")
    st.caption("Recruiter-Grade Multi-Agent Research Assistant")
    st.write("---")
    
    # API Settings
    st.subheader("⚙️ API Configuration")
    env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
    api_key_input = st.text_input(
        "Gemini API Key",
        value=env_key,
        type="password",
        help="Provide your Google Gemini API Key. Will default to environment variable if configured."
    )
    
    # Model Selection
    selected_model = st.selectbox(
        "Gemini Model",
        options=["gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.5-flash"],
        index=0,
        help="Select which LLM to power the agents. gemini-1.5-flash is fast and cost-effective."
    )
    
    st.write("---")
    st.markdown("""
    ### About
    ResearchFlow AI coordinates 4 specialized agents:
    1. **Planner**: Outlines research sections.
    2. **Search**: Searches Web (DuckDuckGo) & extracts relevant findings.
    3. **Summarizer**: Cleans, deduplicates, and condenses.
    4. **Report Writer**: Generates publication-grade Markdown.
    
    *Built with LangGraph & Streamlit.*
    """)

# Main UI
st.title("ResearchFlow AI – Multi-Agent Research Assistant")
st.write("Accelerate your research by deploying a team of autonomous AI agents working in sequence.")

# Topic input
topic = st.text_input("🔍 What topic would you like to research?", placeholder="e.g. Future of Electric Vehicles, Quantum Computing Applications...")

# Start Button
run_button = st.button("🚀 Run Workflow")

# Run LangGraph Workflow
if run_button:
    if not topic.strip():
        st.error("Please enter a research topic first.")
    elif not api_key_input:
        st.error("Please configure your Gemini API Key in the sidebar or .env file.")
    else:
        st.session_state.workflow_running = True
        st.session_state.results = {}
        st.session_state.logs = []
        
        # UI Progress elements
        st.subheader("⛓️ Agent Execution Stream")
        status_container = st.empty()
        
        # Helper to update live progress log
        def update_status(logs_list):
            logs_html = "<div class='status-container'>"
            for log in logs_list:
                logs_html += f"<div>{log}</div>"
            logs_html += "</div>"
            status_container.markdown(logs_html, unsafe_allowed_html=True)
            
        try:
            # Initialize LangGraph graph
            graph = create_workflow_graph()
            
            # Setup initial state
            initial_state = {
                "topic": topic,
                "api_key": api_key_input,
                "sections": [],
                "search_results": [],
                "summary": "",
                "final_report": ""
            }
            
            # Streaming events
            st.session_state.logs.append("🧠 Planner Running...")
            update_status(st.session_state.logs)
            
            planner_done = False
            search_done = False
            summarizer_done = False
            report_done = False
            
            # Stream graph updates
            for event in graph.stream(initial_state):
                for node_name, state_update in event.items():
                    if node_name == "planner" and not planner_done:
                        st.session_state.results["planner"] = state_update
                        st.session_state.logs[-1] = "🧠 Planner Completed!"
                        
                        # Print subtasks in log
                        for idx, sec in enumerate(state_update.get("sections", []), 1):
                            st.session_state.logs.append(f"&nbsp;&nbsp;&nbsp;&nbsp;{idx}. {sec}")
                            
                        st.session_state.logs.append("🔎 Search Running...")
                        update_status(st.session_state.logs)
                        planner_done = True
                        
                    elif node_name == "search" and not search_done:
                        st.session_state.results["search"] = state_update
                        st.session_state.logs[-1] = "🔎 Search Completed!"
                        st.session_state.logs.append("📝 Summarizer Running...")
                        update_status(st.session_state.logs)
                        search_done = True
                        
                    elif node_name == "summarizer" and not summarizer_done:
                        st.session_state.results["summarizer"] = state_update
                        st.session_state.logs[-1] = "📝 Summarizer Completed!"
                        st.session_state.logs.append("📄 Report Writer Running...")
                        update_status(st.session_state.logs)
                        summarizer_done = True
                        
                    elif node_name == "report_writer" and not report_done:
                        st.session_state.results["report_writer"] = state_update
                        st.session_state.logs[-1] = "📄 Report Writer Completed!"
                        st.session_state.logs.append("✅ Workflow Complete")
                        update_status(st.session_state.logs)
                        report_done = True
            
            # Ensure we have the final accumulated state
            final_state = graph.invoke(initial_state)
            
            # Store final results
            st.session_state.results["planner"] = {"sections": final_state.get("sections")}
            st.session_state.results["search"] = {"search_results": final_state.get("search_results")}
            st.session_state.results["summarizer"] = {"summary": final_state.get("summary")}
            st.session_state.results["report_writer"] = {"final_report": final_state.get("final_report")}
            
            # Save report file
            saved_path = save_report(topic, final_state.get("final_report"))
            st.session_state.report_path = saved_path
            
            st.session_state.workflow_running = False
            st.success(f"Report auto-saved successfully in examples directory!")
            
        except Exception as e:
            st.session_state.workflow_running = False
            st.session_state.logs.append(f"❌ Error during workflow: {str(e)}")
            update_status(st.session_state.logs)
            st.error(f"Workflow execution failed: {e}")

# Display Results if they exist in state
if st.session_state.results:
    st.write("---")
    st.subheader("📊 Research Output Viewer")
    
    # Tabs for each step
    tab_report, tab_summary, tab_search, tab_planner = st.tabs([
        "📄 Final Report", 
        "📝 Summary Output", 
        "🔎 Search Output", 
        "🧠 Planner Output"
    ])
    
    # 1. Final Report Tab
    with tab_report:
        report_content = st.session_state.results.get("report_writer", {}).get("final_report", "")
        if report_content:
            st.download_button(
                label="📥 Download Research Report (.md)",
                data=report_content,
                file_name=os.path.basename(st.session_state.report_path) if st.session_state.report_path else "research_report.md",
                mime="text/markdown"
            )
            st.markdown(report_content)
        else:
            st.info("No report generated yet.")
            
    # 2. Summary Tab
    with tab_summary:
        summary_content = st.session_state.results.get("summarizer", {}).get("summary", "")
        if summary_content:
            st.markdown(summary_content)
        else:
            st.info("No summary generated yet.")
            
    # 3. Search Tab
    with tab_search:
        search_results = st.session_state.results.get("search", {}).get("search_results", [])
        if search_results:
            for s in search_results:
                with st.expander(f"📌 Section: {s.get('section', 'Unknown')}", expanded=True):
                    st.markdown(s.get("findings", "No findings available."))
        else:
            st.info("No search findings collected yet.")
            
    # 4. Planner Tab
    with tab_planner:
        sections = st.session_state.results.get("planner", {}).get("sections", [])
        if sections:
            st.markdown("The Planner Agent broke the topic down into these key areas:")
            for idx, sec in enumerate(sections, 1):
                st.markdown(f"**{idx}. {sec}**")
        else:
            st.info("No research sections planned yet.")
elif st.session_state.workflow_running:
    st.info("Running agent workflow. View the agent logs above for updates.")
