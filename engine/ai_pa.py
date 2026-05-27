"""
Personal assistant chat backed by local Ollama and short window memory.
"""

from __future__ import annotations

from collections.abc import Callable

from langchain_classic.chains import ConversationChain
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_community.llms import Ollama
from langchain_core.messages import AIMessage, HumanMessage

from engine import context_builder
from engine.agent_executor import try_handle_actions
from engine.agent_tools import TOOL_HELP
from engine.growth_coach import build_coach_context_block, handle_coach_message
from engine.ollama_health import (
    OLLAMA_BASE,
    OLLAMA_MODEL,
    format_ollama_error,
    get_ollama_options,
)
from storage import chat_history

_MEMORY_TURNS = 5  # ConversationBufferWindowMemory k=5 → up to 10 messages
_ERROR_PREFIX = "Could not reach Ollama"


def _hydrate_memory(memory: ConversationBufferWindowMemory) -> None:
    """Load recent DB turns into LangChain memory (skip failed assistant replies)."""
    try:
        rows = chat_history.get_messages_for_memory(limit=_MEMORY_TURNS * 2)
        for row in rows:
            role = str(row.get("role", "")).strip().lower()
            text = str(row.get("message", "")).strip()
            if not text:
                continue
            if role == "user":
                memory.chat_memory.add_messages([HumanMessage(content=text)])
            elif role == "assistant":
                if text.startswith(_ERROR_PREFIX):
                    continue
                memory.chat_memory.add_messages([AIMessage(content=text)])
    except Exception:
        pass


class AIPA:
    """Conversational PA using phi3:mini on Ollama with rolling memory."""

    def __init__(self) -> None:
        opts = get_ollama_options()
        from engine.ollama_health import get_active_model
        active_model = get_active_model()
        self._llm = Ollama(
            model=active_model,
            base_url=OLLAMA_BASE,
            temperature=0.3,
            num_ctx=opts.get("num_ctx"),
            num_predict=opts.get("num_predict"),
            num_thread=opts.get("num_thread"),
        )
        self._memory = ConversationBufferWindowMemory(k=_MEMORY_TURNS, return_messages=False)
        _hydrate_memory(self._memory)
        self._chain = ConversationChain(llm=self._llm, memory=self._memory)

    def _apply_ollama_options(self, options: dict) -> None:
        try:
            self._llm.num_ctx = options.get("num_ctx")
            self._llm.num_predict = options.get("num_predict")
            self._llm.num_thread = options.get("num_thread")
        except Exception:
            pass

    def chat(
        self,
        user_message: str,
        *,
        confirm: Callable[[str], bool] | None = None,
        agent_mode: bool = True,
    ) -> str:
        msg = str(user_message)
        try:
            chat_history.save_message("user", msg)
        except Exception:
            pass

        try:
            coach_reply = handle_coach_message(msg)
            if coach_reply is not None:
                try:
                    chat_history.save_message("assistant", coach_reply)
                except Exception:
                    pass
                return coach_reply
        except Exception:
            pass

        if agent_mode:
            try:
                action_reply = try_handle_actions(msg, confirm=confirm)
                if action_reply is not None:
                    try:
                        chat_history.save_message("assistant", action_reply)
                    except Exception:
                        pass
                    return action_reply
            except Exception:
                pass

        try:
            ctx = context_builder.build_live_context(include_processes=False)
            self._llm.system = ctx + "\n\n" + TOOL_HELP + build_coach_context_block()
        except Exception:
            try:
                self._llm.system = "You are SysMind, a helpful Windows laptop assistant."
            except Exception:
                pass

        reply = ""
        tiers = [
            get_ollama_options(),
            {"num_ctx": 512, "num_predict": 192, "num_thread": 1},
            {"num_ctx": 256, "num_predict": 128, "num_thread": 1},
        ]
        last_exc: Exception | None = None
        for opts in tiers:
            try:
                self._apply_ollama_options(opts)
                reply = str(self._chain.predict(input=msg)).strip()
                last_exc = None
                break
            except Exception as e:
                last_exc = e
                low = str(e).lower()
                if "memory" not in low and "allocate" not in low and "500" not in low:
                    break

        if last_exc is not None:
            reply = format_ollama_error(last_exc)

        try:
            chat_history.save_message("assistant", reply)
        except Exception:
            pass
        return reply
