# Automated Devil’s Advocate Panel: Multi-Agent Proposal Stress-Testing System

An interactive multi-agent evaluation system built with **Python** and **Streamlit** that stress-tests project proposals, system architectures, and product ideas before implementation begins.

## Overview

Early-stage ideas often fail due to unexamined assumptions around technical feasibility, user adoption, operating cost, or hidden edge cases. **Automated Devil’s Advocate Panel** normalizes raw proposals into a structured brief, runs specialized adversarial critic agents in parallel using the **Gemini API**, validates outputs with **Pydantic** schemas, and synthesizes conflicting viewpoints into a **Panel Chair Verdict**.

## Key Features

* **Structured Brief Normalization:** Extracts and standardizes free-form project ideas and domain context into a consistent proposal brief before critique.
* **Parallel Adversarial Advocates:** Evaluates proposals concurrently across distinct critical lenses (such as feasibility/engineering, user adoption, cost/risk, and falsification) with configurable critique strictness.
* **Panel Chair Synthesis:** Consolidates competing critiques, trade-offs, and failure modes into an actionable verdict.
* **Schema-Validated Outputs:** Uses **Pydantic** models to enforce consistent, structured data across extraction, critique, and synthesis stages.
* **Interactive Streamlit UI & Sample Ideas:** Provides a clean interface to configure active advocates and strictness levels, test sample ideas from ``sample_ideas.json``, and inspect results.
* ### Clone Repository
git clone [https://github.com/Daniel3864/Devil-s-Advocate-Panel-Multi-Agent-Proposal-Stress-Testing-System.git](https://github.com/Daniel3864/Devil-s-Advocate-Panel-Multi-Agent-Proposal-Stress-Testing-System.git)
cd Devil-s-Advocate-Panel-Multi-Agent-Proposal-Stress-Testing-System

### Create and Activate a Virtual Environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

### Install Dependencies
pip install -r requirements.txt

### Configure Environment Variables
GEMINI_API_KEY=your_api_key_here

### Running the Application
streamlit run app.py

### Project Structure

````text

├── app.py               # Streamlit user interface and workflow controls
├── orchestrator.py      # Multi-agent execution, concurrency, and model configuration
├── prompts.py           # Role prompts for brief extraction, advocates, and Panel Chair
├── schemas.py           # Pydantic schemas for structured inputs and outputs
├── sample_ideas.json    # Sample project proposals for quick testing
├── requirements.txt     # Python package dependencies
└── .gitignore           # Excludes virtual environments, secrets, and cache files








