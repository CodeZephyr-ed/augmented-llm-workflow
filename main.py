"""Run the Augmented LLM Workflow from the command line."""

import sys

from workflows import run_workflow

prompt = " ".join(sys.argv[1:]).strip() or input("Ask something: ").strip()

if not prompt:
    print("Please provide a prompt.")
    sys.exit(1)

result = run_workflow(prompt)

print(f"[Route: {result['route']}] {result['reason']}")
if result["route"] == "parallel":
    print(f"[Subtasks] {result['subtasks']}")
elif result["route"] == "optimize":
    print(f"[Evaluator-Optimizer] tries={result['tries']}, passed={result['passed']}")

print("\n" + result["output"])
