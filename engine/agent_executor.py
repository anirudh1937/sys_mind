"""Run parsed agent actions (with optional user confirmation)."""

from __future__ import annotations

from collections.abc import Callable

from engine.action_parser import ParsedAction, parse_user_message
from engine.agent_tools import TOOL_HELP, execute_tool


def try_handle_actions(
    user_message: str,
    *,
    confirm: Callable[[str], bool] | None = None,
    auto_approve_help: bool = True,
) -> str | None:
    """
    If the message requests an install/download/run, execute and return result text.
    Returns None when the message should go to normal LLM chat.
    """
    actions = parse_user_message(user_message)
    if not actions:
        return None

    if len(actions) == 1 and actions[0].action == "help":
        return TOOL_HELP

    results: list[str] = []
    for act in actions:
        if act.action == "help":
            results.append(TOOL_HELP)
            continue
        if confirm is not None:
            if not confirm(act.description):
                results.append(f"Skipped: {act.description}")
                continue
        elif not auto_approve_help:
            return "Agent action needs approval. Enable agent mode or confirm in the dialog."

        if act.action == "help":
            results.append(TOOL_HELP)
        else:
            results.append(execute_tool(act.action, act.params))

    return "\n\n---\n\n".join(results)
