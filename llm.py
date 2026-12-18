"""Simple helper functions to talk to an LLM (OpenRouter, Gemini, or OpenAI)."""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_client = None


def get_client():
    """Create and reuse one OpenAI-compatible client from .env settings."""
    global _client
    if _client is None:
        api_key = os.getenv("LLM_API_KEY")
        if not api_key:
            raise ValueError("LLM_API_KEY is missing. Copy .env.example to .env and add your key.")
        base_url = os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1")
        _client = OpenAI(api_key=api_key, base_url=base_url)
    return _client


def get_model():
    return os.getenv("LLM_MODEL", "nvidia/nemotron-3-ultra-550b-a55b:free")


def ask_llm(prompt, system=None, temperature=0.2):
    """Send a prompt to the LLM and get plain text back."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = get_client().chat.completions.create(
        model=get_model(),
        messages=messages,
        temperature=temperature,
    )
    return (response.choices[0].message.content or "").strip()


def ask_json(prompt, system=None):
    """Ask the LLM to reply ONLY in JSON and return it as a Python dict."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = get_client().chat.completions.create(
        model=get_model(),
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.0,
    )
    text = (response.choices[0].message.content or "{}").strip()

    # Strip ```json ... ``` markdown fences if a model adds them
    if text.startswith("```"):
        text = "\n".join(text.splitlines()[1:-1]).strip()
    return json.loads(text)


def ask_with_tools(prompt, tools, tool_schemas, max_steps=5):
    """Let the LLM call Python functions (tools) in a loop until it finishes."""
    messages = [{"role": "user", "content": prompt}]

    for _ in range(max_steps):
        response = get_client().chat.completions.create(
            model=get_model(),
            messages=messages,
            tools=tool_schemas,
            temperature=0.2,
        )
        msg = response.choices[0].message

        # If the LLM didn't ask for any tool, return its final answer
        if not msg.tool_calls:
            return (msg.content or "").strip()

        # Save what the LLM asked for
        messages.append(msg.model_dump())

        # Run each tool in Python and send the result back to the LLM
        for call in msg.tool_calls:
            name = call.function.name
            fn = tools.get(name)
            try:
                args = json.loads(call.function.arguments or "{}")
                result = str(fn(**args)) if fn else f"Error: unknown tool '{name}'"
            except Exception as err:
                result = f"Error: {err}"

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result,
            })

    return "Stopped: reached max tool steps."
