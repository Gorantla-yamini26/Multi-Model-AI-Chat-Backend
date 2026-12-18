"""Allow-listed function/tool dispatcher with simple input validation."""
from typing import Any, Callable


def add_numbers(arguments: dict[str, Any]) -> dict[str, float]:
    a, b = arguments.get("a"), arguments.get("b")
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise ValueError("Tool 'add_numbers' requires numeric 'a' and 'b'.")
    return {"result": a + b}


TOOLS: dict[str, Callable[[dict[str, Any]], dict]] = {
    "add_numbers": add_numbers,
}


def dispatch_tool(name: str, arguments: dict[str, Any]) -> dict:
    if name not in TOOLS:
        raise ValueError(f"Unknown tool '{name}'.")
    return TOOLS[name](arguments)
