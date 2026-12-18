"""Simple Python tools the LLM can use."""

import ast
from datetime import datetime, timezone
import operator
from pathlib import Path

_MATH_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_math(node):
    if isinstance(node, ast.Expression):
        return _safe_math(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _MATH_OPS:
        return _MATH_OPS[type(node.op)](_safe_math(node.left), _safe_math(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _MATH_OPS:
        return _MATH_OPS[type(node.op)](_safe_math(node.operand))
    raise ValueError("Only basic math expressions are allowed.")


def calculate(expression):
    """Evaluate a basic math expression like '12 * (4 + 3)'."""
    return str(_safe_math(ast.parse(expression, mode="eval")))


def get_current_time():
    """Return the current UTC date and time."""
    return datetime.now(timezone.utc).isoformat()


def read_file(path):
    """Read text from a local file (first 8000 characters)."""
    file_path = Path(path).expanduser()
    if not file_path.is_file():
        return f"Error: file not found: {file_path}"
    return file_path.read_text(encoding="utf-8", errors="replace")[:8000]


def list_files(directory="."):
    """List files and folders inside a directory."""
    folder = Path(directory).expanduser()
    if not folder.is_dir():
        return f"Error: folder not found: {folder}"
    items = sorted(p.name + ("/" if p.is_dir() else "") for p in folder.iterdir())
    return "\n".join(items[:100]) or "(empty folder)"


# 1. Python functions we can run
TOOLS = {
    "calculate": calculate,
    "get_current_time": get_current_time,
    "read_file": read_file,
    "list_files": list_files,
}

# 2. Descriptions sent to the LLM so it knows how to call each tool
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Calculate a basic math expression like '12 * (4 + 3)'.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current UTC date and time.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the contents of a local text file.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files and folders in a directory.",
            "parameters": {
                "type": "object",
                "properties": {"directory": {"type": "string"}},
            },
        },
    },
]
