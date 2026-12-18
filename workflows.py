"""Simple LLM workflows: Routing, Parallel Workers, and Evaluator-Optimizer."""

from concurrent.futures import ThreadPoolExecutor

from llm import ask_json, ask_llm, ask_with_tools
from tools import TOOL_SCHEMAS, TOOLS


def parallel_workers(task):
    """Split a big task into subtasks, run them in parallel, and combine the results."""
    plan = ask_json(
        prompt=f"Task: {task}",
        system=(
            "Break this task into 2 to 4 smaller subtasks that can be answered independently. "
            'Return JSON: {"subtasks": ["subtask 1", "subtask 2", ...]}'
        ),
    )
    subtasks = plan.get("subtasks", [task])[:4]

    # Run all subtasks at the same time
    with ThreadPoolExecutor(max_workers=len(subtasks)) as pool:
        worker_answers = list(
            pool.map(lambda sub: ask_llm(f"Main task: {task}\nFocus on: {sub}"), subtasks)
        )

    combined = "\n\n".join(
        f"Subtask: {sub}\nResult: {ans}" for sub, ans in zip(subtasks, worker_answers)
    )
    final_answer = ask_llm(
        f"Task: {task}\n\nWorker results:\n{combined}\n\nCombine these into one clear final answer."
    )
    return final_answer, subtasks


def evaluator_optimizer(task, max_tries=3):
    """Write a draft, grade it with an evaluator LLM, and improve it until it passes."""
    draft = ""
    feedback = ""

    for attempt in range(1, max_tries + 1):
        if attempt == 1:
            draft = ask_llm(f"Task: {task}")
        else:
            draft = ask_llm(
                f"Task: {task}\n\nPrevious draft:\n{draft}\n\nFeedback to fix:\n{feedback}\n\nWrite an improved version."
            )

        grade = ask_json(
            prompt=f"Task: {task}\n\nDraft:\n{draft}",
            system=(
                "You are a strict reviewer. Check if the draft is accurate, clear, and complete. "
                'Return JSON: {"passed": true or false, "feedback": "short reason"}'
            ),
        )
        if grade.get("passed"):
            return draft, attempt, True
        feedback = grade.get("feedback", "Make it clearer and more complete.")

    return draft, max_tries, False


def run_workflow(prompt):
    """Automatically choose the best workflow based on the user's prompt."""
    decision = ask_json(
        prompt=f"Available tools: {list(TOOLS.keys())}\nUser prompt: {prompt}",
        system=(
            "Pick the best route for the user prompt:\n"
            '- "direct": simple factual question\n'
            '- "tools": needs math, current time, reading a file, or listing files\n'
            '- "parallel": comparison, pros/cons, or broad multi-part question\n'
            '- "optimize": writing, coding, or explanation that improves with review\n'
            'Return JSON: {"route": "direct|tools|parallel|optimize", "reason": "short reason"}'
        ),
    )

    route = decision.get("route", "direct")
    reason = decision.get("reason", "")

    if route == "tools":
        output = ask_with_tools(prompt, TOOLS, TOOL_SCHEMAS)
        return {"route": "tools", "reason": reason, "output": output}

    if route == "parallel":
        output, subtasks = parallel_workers(prompt)
        return {"route": "parallel", "reason": reason, "subtasks": subtasks, "output": output}

    if route == "optimize":
        output, tries, passed = evaluator_optimizer(prompt)
        return {"route": "optimize", "reason": reason, "tries": tries, "passed": passed, "output": output}

    return {"route": "direct", "reason": reason, "output": ask_llm(prompt)}
