# Architectural Design Document - ResearchFlow AI

This document details the architectural decisions, design patterns, and engineering choices implemented in **ResearchFlow AI – Multi-Agent Research Assistant**.

---

## 1. Architectural Decisions

ResearchFlow AI is designed as a modular, stateful multi-agent system orchestrating four specialized agents. The flow of control and data is managed using a directed graph.

```
                  ┌──────────────────────┐
                  │      User Input      │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │    Planner Agent     │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     Search Agent     │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │   Summarizer Agent   │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │ Report Writer Agent  │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     Final Report     │
                  └──────────────────────┘
```

---

## 2. Why LangGraph Was Chosen

Orchestrating multi-agent systems requires clear state management and coordination. We selected **LangGraph** for several key reasons:

1. **State Management**: LangGraph enforces a single, central state (`AgentState`) schema. Each node receives the current state, performs its execution, and returns state updates which are merged back. This eliminates data leakage and simplifies logging.
2. **Explicit Node & Edge Definitions**: By defining nodes and edges explicitly in Python, the agent flow is highly deterministic and transparent, avoiding complex black-box agent loops.
3. **Sequential Workflow & Handoffs**: LangGraph naturally models sequential workflows and makes agent handoffs explicit. It provides clear hooks for streaming state changes, which allows us to update the UI progress in real-time.
4. **Resiliency and Human-in-the-loop**: LangGraph supports checkpointing and interrupts, allowing us to scale the application to include human verification steps in the future.

---

## 3. Agent Role Separation

To maximize output quality, the research workload is broken down into specialized agents, each with a single, clear responsibility:

*   **Planner Agent**: 
    *   **Role**: Analyzes the research topic and defines a research plan.
    *   **Output**: List of 3 to 5 subtopics/sections.
    *   **Goal**: Ensure breadth and structure. By separating planning from writing, we avoid narrow or disorganized reports.
*   **Search Agent**: 
    *   **Role**: Conducts targeted web queries for each plan section.
    *   **Output**: Raw search findings and retrieved snippets.
    *   **Goal**: Gather up-to-date facts and statistics. It runs in a loop across all sections to ensure deep, evidence-based content.
*   **Summarizer Agent**: 
    *   **Role**: Aggregates all search findings.
    *   **Output**: Cohesive, deduplicated, and unified summary.
    *   **Goal**: Condense information, remove repetitions, and resolve conflicting reports from search engines.
*   **Report Writer Agent**: 
    *   **Role**: Formats the final research document.
    *   **Output**: A publication-ready Markdown report.
    *   **Goal**: Focus entirely on professional tone, styling, structure, formatting (headings, bullet points, references), and synthesis.

---

## 4. Workflow Reasoning

A sequential flow is optimal for compiling research:
1. Writing a report directly from a topic often yields generic content. 
2. Planning beforehand identifies what specific aspects to research.
3. Searching gathers factual evidence for each of those aspects.
4. Summarizing synthesizes findings so the final writer has a structured, non-repetitive knowledge base to build upon.
5. Report writing styles this information into its final structure.

---

## 5. Challenges Faced & Solutions

*   **Challenge**: Rate limits or network failures during DuckDuckGo search could break the agent execution.
    *   **Solution**: We built a robust search utility with try-catch blocks. If web search fails, the Search Agent falls back to generating factual findings based on Gemini's internal knowledge base, allowing the pipeline to finish successfully.
*   **Challenge**: Streamlit's execution model causes pages to rerun from top-to-bottom on user interactions, which would trigger the entire LangGraph pipeline again.
    *   **Solution**: We utilized `st.session_state` to store execution logs and agent outputs. Clicking tabs or using the download button reads from session state without re-invoking the agents.
*   **Challenge**: Extracting structured output consistently from LLMs.
    *   **Solution**: We utilized Google Gemini's native structured JSON outputs with Pydantic schemas, guaranteeing that the outputs match the expected format and parse successfully.

---

## 6. Limitations

*   **DuckDuckGo Limits**: DuckDuckGo search can occasionally throttle requests if queried rapidly.
*   **Context Window**: Extremely long research findings may hit token limits on smaller context windows.
*   **Static Search**: The search agent does not browse deep inside URLs; it relies on search snippets and descriptions.

---

## 7. Future Improvements

*   **Deep Crawler**: Integrate a web scraper (e.g. Playwright or BeautifulSoup) to download full page contents from the top search links.
*   **Human-in-the-loop**: Add an approval screen after the Planner stage, allowing the user to edit or add sections before the search starts.
*   **Parallel Search**: Execute search queries for sections in parallel using LangGraph's parallel node execution.
*   **Multi-source validation**: Compare findings from Google Search, Tavily, and Wikipedia to enhance credibility.
