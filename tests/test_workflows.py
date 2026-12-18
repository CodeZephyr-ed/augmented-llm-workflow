import pytest

import workflows
from tools import calculate, list_files, read_file


def test_direct_route(monkeypatch):
    monkeypatch.setattr(workflows, "ask_json", lambda *a, **kw: {"route": "direct", "reason": "simple"})
    monkeypatch.setattr(workflows, "ask_llm", lambda *a, **kw: "Tokyo")

    result = workflows.run_workflow("Capital of Japan?")
    assert result == {"route": "direct", "reason": "simple", "output": "Tokyo"}


def test_tools_route(monkeypatch):
    monkeypatch.setattr(workflows, "ask_json", lambda *a, **kw: {"route": "tools", "reason": "math"})
    monkeypatch.setattr(workflows, "ask_with_tools", lambda *a, **kw: "84")

    result = workflows.run_workflow("What is 12 * 7?")
    assert result["route"] == "tools"
    assert result["output"] == "84"


def test_parallel_route(monkeypatch):
    answers = iter([
        {"route": "parallel", "reason": "comparison"},
        {"subtasks": ["Python pros", "Go pros"]},
    ])
    monkeypatch.setattr(workflows, "ask_json", lambda *a, **kw: next(answers))
    monkeypatch.setattr(workflows, "ask_llm", lambda prompt, **kw: f"answer:{prompt[:10]}")

    result = workflows.run_workflow("Compare Python and Go")
    assert result["route"] == "parallel"
    assert result["subtasks"] == ["Python pros", "Go pros"]


def test_evaluator_optimizer_retries(monkeypatch):
    grades = iter([
        {"passed": False, "feedback": "Add examples"},
        {"passed": True, "feedback": "Good"},
    ])
    monkeypatch.setattr(workflows, "ask_json", lambda *a, **kw: next(grades))
    monkeypatch.setattr(workflows, "ask_llm", lambda prompt, **kw: "improved draft" if "Add examples" in prompt else "first draft")

    output, tries, passed = workflows.evaluator_optimizer("Explain APIs")
    assert passed is True
    assert tries == 2
    assert output == "improved draft"


def test_tools_helpers(tmp_path):
    assert calculate("12 * (4 + 3)") == "84"
    with pytest.raises(ValueError):
        calculate("__import__('os')")

    sample = tmp_path / "hi.txt"
    sample.write_text("hello", encoding="utf-8")
    assert read_file(str(sample)) == "hello"
    assert "hi.txt" in list_files(str(tmp_path))
