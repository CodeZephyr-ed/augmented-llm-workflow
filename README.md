# Augmented LLM Workflow

A simple, beginner-friendly Python project showing how to build an **Augmented LLM** and automatic **Agentic Workflows** from scratch—using **OpenRouter** (or **Gemini**) via the standard `openai` Python client library, without heavy frameworks.

---

## Workflows Implemented

You pass any prompt to `main.py`, and the program automatically picks and runs the right workflow:

1. **Routing (`run_workflow` in `workflows.py`)**  
   Classifies your prompt as JSON and dispatches it to `direct`, `tools`, `parallel`, or `optimize`.
2. **Parallelization (`parallel_workers` in `workflows.py`)**  
   Runs multiple LLM calls concurrently using `ThreadPoolExecutor` instead of waiting one by one.
3. **Orchestrator-Workers (`parallel_workers` in `workflows.py`)**  
   An orchestrator LLM breaks broad or comparison prompts into 2–4 subtasks, dispatches them to parallel workers, and combines their outputs into one final answer.
4. **Evaluator-Optimizer (`evaluator_optimizer` in `workflows.py`)**  
   Generates a draft, has a strict Evaluator LLM grade it (`passed` + `feedback`), and loops up to 3 times to refine the output until it passes.

*(All built on top of the **Augmented LLM** helpers in `llm.py` and `tools.py` for structured JSON outputs and Python tool calling: `calculate`, `get_current_time`, `read_file`, and `list_files`.)*

---

## Files in This Project

```text
augmented-llm-workflow/
├── main.py          # Run any prompt from the terminal
├── llm.py           # Helper functions: ask_llm, ask_json, ask_with_tools
├── tools.py         # Python functions the LLM is allowed to call
├── workflows.py     # Routing, Parallelization, Orchestrator-Workers, Evaluator-Optimizer
├── tests/           # Simple unit tests (mocked, no API cost)
├── .env.example     # Template for your API key (copy to .env)
├── .gitignore       # Keeps .env (secret key) and .venv out of Git
└── requirements.txt # Libraries needed (openai, python-dotenv, pytest)
```

---

## How to Set Up & Run

### 1. Create a virtual environment and install packages (with `uv`)
```bash
uv venv
uv pip install -r requirements.txt
```

### 2. Add your API key
```bash
cp .env.example .env
```
Edit `.env` and paste your OpenRouter or Gemini key:
```env
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_API_KEY=your_key_here
LLM_MODEL=nvidia/nemotron-3-ultra-550b-a55b:free
```

### 3. Run it!
```bash
.venv/bin/python main.py "What is 128 * 49?"
.venv/bin/python main.py "Read requirements.txt and explain what each package does"
.venv/bin/python main.py "Compare Python and Go for beginners"
.venv/bin/python main.py "Write a short Python function to reverse a string"
```

Or run with no arguments to type interactively:
```bash
.venv/bin/python main.py
```

---

## Run Tests

```bash
.venv/bin/python -m pytest -v
```
