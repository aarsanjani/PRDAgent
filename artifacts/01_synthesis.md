The Antigravity 2.0 system is designed as a robust, multi-agent pipeline orchestrated by a State Control Harness to overcome the limitations of its monolithic 1.0 predecessor. Its core objective is to automate software engineering workflows by processing diverse inputs and generating high-density system prompts or code.

---

### **Unified Structural Context Core Model: Antigravity 2.0**

#### **1. System Overview**

*   **Name:** Antigravity 2.0
*   **Goal:** Overcome limitations of Antigravity 1.0's monolithic architecture, improve state management, ensure output integrity, and enable comprehensive telemetry.
*   **Core Principles / Pillars:**
    1.  **Sequential Multi-Agent Pipeline:** Each agent has a single, well-defined responsibility.
    2.  **State Control Harness:** Governs the pipeline, ensuring zero drifting lineage through output schema inspection.
    3.  **Telemetry Boundaries:** Monitor execution velocity and detect anomalies, triggering safe recovery fallbacks.
*   **Implementation Platform:** ADK (Agents Development Kit - implied from "Let's get this system built in ADK")

#### **2. Core Components**

##### **2.1. High-Level Orchestration & Infrastructure**

*   **Multi-Modal Ingestion Gateway**
    *   **Responsibility:** Intake and standardize diverse input formats.
    *   **Inputs:** DOCUMENT (DOCX, PDF), EMAIL, API ENDPOINT, TEXT INPUT, CHAT LOG.
    *   **Output:** Standardized input stream to the Ingestion Agent.
*   **State Control Harness**
    *   **Responsibility:** Govern the sequential multi-agent pipeline, orchestrate agent execution, inspect intermediate outputs, and manage overall system state.
    *   **Key Functions:**
        *   Inspects the output schema of each agent step before promoting to the next.
        *   Monitors agent execution velocity via Telemetry Boundaries.
        *   Triggers the Error Recovery Routine upon velocity drop or anomaly detection.
    *   **Control Flow:** Directs data flow between agents, inspects all intermediate outputs, triggers recovery.
*   **Telemetry Boundaries**
    *   **Responsibility:** Provide monitoring, logging, and data tracking across the entire system.
    *   **Scope:** Encompasses all agents, the Multi-Modal Ingestion Gateway, and the State Control Harness.
    *   **Monitored Aspects:** Agent execution velocity, state transitions, token consumption (implied from 1.0 limitations).
    *   **Trigger Mechanism:** Feeds data to the State Control Harness for anomaly detection.
*   **Error Recovery Routine**
    *   **Responsibility:** Handle execution failures, anomalies, or stuck agents, providing a safe fallback mechanism.
    *   **Triggered By:** State Control Harness (primarily), potentially direct fallback from agents (e.g., System Prompt Compiler).
    *   **Actions:** Retry, Fallback, safe recovery actions.

##### **2.2. Sequential Agent Pipeline**

*   **Orchestration:** Governed by the State Control Harness.
*   **Inter-Agent Communication:** Sequential data flow with schema validation at each step.

1.  **Ingestion Agent**
    *   **Responsibility:** Initial processing of raw input data.
    *   **Input:** Standardized stream from Multi-Modal Ingestion Gateway (containing transcripts, documents, architecture diagrams, etc.).
    *   **Output:** Unified Domain Semantic Model.
    *   **Upstream:** Multi-Modal Ingestion Gateway
    *   **Downstream:** PRD Agent
2.  **PRD Agent**
    *   **Responsibility:** Generate Product Requirements Document.
    *   **Input:** Unified Domain Semantic Model.
    *   **Output:** Product Requirements Document (PRD).
    *   **Upstream:** Ingestion Agent
    *   **Downstream:** Requirements Agent
3.  **Requirements Agent**
    *   **Responsibility:** Refine detailed technical requirements.
    *   **Input:** Product Requirements Document (PRD).
    *   **Output:** Refined Detailed Requirements.
    *   **Upstream:** PRD Agent
    *   **Downstream:** User Stories Agent
4.  **User Stories Agent**
    *   **Responsibility:** Generate Agile User Stories.
    *   **Input:** Refined Detailed Requirements.
    *   **Output:** Agile User Stories.
    *   **Upstream:** Requirements Agent
    *   **Downstream:** UI Wireframes Agent
5.  **UI Wireframes Agent**
    *   **Responsibility:** Create UI Wireframe Mockups, including component layout grids.
    *   **Input:** Agile User Stories.
    *   **Output:** UI Wireframe Mockups (in structured markdown or declarative structures).
    *   **Upstream:** User Stories Agent
    *   **Downstream:** System Prompt Compiler
6.  **System Prompt Compiler**
    *   **Responsibility:** Compile all upstream documents and artifacts into a high-density system prompt or final code.
    *   **Input:** UI Wireframe Mockups (structured markdown/declarative structures) and potentially all preceding agent outputs (Unified Domain Semantic Model, PRD, Refined Detailed Requirements, Agile User Stories).
    *   **Output:** Final output generation: High-density System Prompt / Prompt / Code.
    *   **Upstream:** UI Wireframes Agent (and implicitly, all preceding agents via their artifacts).
    *   **Downstream:** None (terminal agent), can trigger Error Recovery Routine for fallback.

#### **3. Data Flows & Artifacts**

*   **Input Data Types:** Transcripts, Documents (DOCX, PDF), Architecture Diagrams, Emails, API Endpoint data, Text Inputs, Chat Logs.
*   **Intermediate Artifacts:**
    *   Unified Domain Semantic Model (from Ingestion Agent)
    *   Product Requirements Document (PRD) (from PRD Agent)
    *   Refined Detailed Requirements (from Requirements Agent)
    *   Agile User Stories (from User Stories Agent)
    *   UI Wireframe Mockups (structured markdown/declarative structures) (from UI Wireframes Agent)
*   **Final Output Artifacts:**
    *   High-density System Prompt
    *   Prompt / Code

#### **4. Antigravity 1.0 Limitations (Addressed by 2.0)**

*   **Context Drift:** Agents lost track of constraints; addressed by State Control Harness and single-responsibility agents.
*   **No State Validation:** Outputs fed directly without schema checking; addressed by Harness's output schema inspection.
*   **Lack of Telemetry:** No metrics for token consumption, speed, state accuracy; addressed by Telemetry Boundaries and Harness monitoring.
*   **Mono-modality:** Only text-based files; addressed by Multi-Modal Ingestion Gateway and Ingestion Agent's ability to process architecture diagrams.