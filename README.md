# Augmented LLM Workflow

A simple, beginner-friendly Python project showing how to build an **Augmented LLM** and automatic **Workflows** from scratch using only the `openai` SDK.

You pass any prompt to `main.py`, and the LLM automatically decides how to handle it:
- **`direct`** — simple Q&A (1 LLM call)
- **`tools`** — uses Python tools (`calculate`, `get_current_time`, `read_file`, `list_files`)
- **`parallel`** — splits big questions into subtasks, runs workers in parallel, and combines the answers
- **`optimize`** — writes a draft, grades it with an Evaluator LLM, and improves it until it passes

---

## Files in This Project

```text
augmented-llm-workflow/
├── main.py          # Run any prompt from the terminal
├── llm.py           # Helper functions: ask_llm, ask_json, ask_with_tools
├── tools.py         # Python functions the LLM is allowed to call
├── workflows.py     # Routing, Parallel Workers, and Evaluator-Optimizer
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

---

## How to Push This Repo to GitHub (Git Basics)

1. Create a new empty repository on GitHub called `augmented-llm-workflow` (don't check "Add a README").
2. Run these commands inside this folder:
```bash
git status                              # Check what files will be saved (.env is safely hidden!)
git add .                               # Stage all files
git commit -m "Initial commit"          # Save a snapshot
git remote add origin <YOUR_REPO_URL>   # Connect to GitHub
git push -u origin main                 # Upload to GitHub
```
