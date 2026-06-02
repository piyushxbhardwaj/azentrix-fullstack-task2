# ResearchFlow AI – Multi-Agent Research Assistant

ResearchFlow AI is an advanced, recruiter-grade multi-agent research assistant built using **LangGraph** for orchestration, **Google Gemini API** for cognitive processing, and **Streamlit** for a premium web interface.

The application coordinate four specialized agents working in sequence to analyze a topic, gather data from the web, resolve redundancies, and generate a professional, formatted research report.

---

## 📸 Demo & Screenshots

### Live Workflow Stream & Output Tabs
![ResearchFlow AI Interface](screenshots/app_interface.png)

---

## ⚙️ Features

*   **Multi-Agent Coordination**: Orchestrated using LangGraph to guarantee strict, deterministic state transitions.
*   **Structured Output Parsing**: Uses Gemini's native structured JSON schemas to ensure reliable agent communication.
*   **Robust Web Search**: Built-in DuckDuckGo search integration with automatic failovers and retry limits.
*   **Live Stream Progress**: Real-time visualization of agent status (Planner, Search, Summarizer, Report Writer) directly in the UI.
*   **Report Generation & Download**: Renders the final markdown report with tables, references, and formatted headers, and supports downloading.
*   **Persistence**: Automatically saves every research run locally under the `examples/` directory.

---

## 🛠️ Tech Stack

*   **Orchestration**: LangGraph
*   **AI Model**: Google Gemini (`gemini-1.5-flash` / `gemini-1.5-pro` / `gemini-2.5-flash`)
*   **Frontend**: Streamlit (Vanilla CSS customization)
*   **Search Engine**: DuckDuckGo
*   **Configuration**: python-dotenv, Pydantic (data structures)

---

## 🧠 Multi-Agent Architecture

ResearchFlow AI breaks down research creation into four distinct steps handled by separate agents:

1.  **Planner Agent**
    *   *Role*: Analyzes the user's research topic and divides it into 3 to 5 logical sections/subtasks.
    *   *Output*: Topic and list of subtasks in a Pydantic-enforced JSON format.
2.  **Search Agent**
    *   *Role*: Researches each of the planner's proposed sections using the web search utility.
    *   *Output*: Extracted facts, figures, and sources.
3.  **Summarizer Agent**
    *   *Role*: Consolidates all search results.
    *   *Output*: Clean, deduplicated, and unified summary text.
4.  **Report Writer Agent**
    *   *Role*: Takes the summary and details to generate a highly detailed, professional markdown report.
    *   *Output*: Fully formatted report with sections, references, and summaries.

---

## 📈 LangGraph Workflow

The agents are organized into a sequential StateGraph.

![Workflow Diagram](workflow.png)

```
[User Input]
     │
     ▼
[Planner Node] (Generates Research Sections)
     │
     ▼
[Search Node] (Performs DuckDuckGo Search for Each Section)
     │
     ▼
[Summarizer Node] (Deduplicates and Cleans Findings)
     │
     ▼
[Report Writer Node] (Writes Markdown Report)
     │
     ▼
[Final Report / Auto-Save]
```

---

## 📂 Folder Structure

```
azentrix-fullstack-task2/
├── .env.example
├── .gitignore
├── app.py              # Streamlit Web App
├── main.py             # CLI Runner
├── requirements.txt    # Package Dependencies
├── DESIGN.md           # Architectural decisions
├── README.md           # Project Documentation
├── workflow.png        # Workflow Diagram Image
├── agents/             # Agent Modules
│   ├── planner.py
│   ├── search.py
│   ├── summarizer.py
│   └── report_writer.py
├── graph/              # LangGraph Workflow Orchestrator
│   └── workflow.py
├── utils/              # Client & Search Utilities
│   ├── gemini_client.py
│   └── search_tool.py
├── examples/           # Saved Research Runs (Real Outputs)
│   ├── ai_in_healthcare.md
│   ├── climate_change_tech.md
│   ├── future_of_evs.md
│   └── generated_report_*.md
└── screenshots/        # Application Screenshots
```

---

## 🚀 Setup Instructions

### Prerequisites
*   Python 3.10+
*   Google Gemini API Key (obtained from [Google AI Studio](https://aistudio.google.com/))

### 1. Clone & Navigate
```bash
git clone https://github.com/piyushxbhardwaj/azentrix-fullstack-task2.git
cd azentrix-fullstack-task2
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Run Streamlit UI
```bash
streamlit run app.py
```

### 5. Run via CLI (Offline Mode)
```bash
python main.py "Quantum Computing Applications"
```

---

## 📝 Example Outputs

Generated outputs are automatically saved to `examples/`. You can view pre-generated reports here:
- [AI in Healthcare](file:///d:/Project/ResearchFlow%20AI%20%E2%80%93%20Multi-Agent%20Research%20Assistant/examples/ai_in_healthcare.md)
- [Climate Change Technology](file:///d:/Project/ResearchFlow%20AI%20%E2%80%93%20Multi-Agent%20Research%20Assistant/examples/climate_change_tech.md)
- [Future of Electric Vehicles](file:///d:/Project/ResearchFlow%20AI%20%E2%80%93%20Multi-Agent%20Research%20Assistant/examples/future_of_evs.md)
