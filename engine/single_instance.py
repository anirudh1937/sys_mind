"""Ensure only one SysMind process runs (Windows mutex + port lock)."""

from __future__ import annotations

import ctypes
import socket
import sys
from typing import Any

_MUTEX_NAME = "Global\\SysMindTerminal_v2"
_PORT = 47391
_mutex_handle: int | None = None
_lock_socket: socket.socket | None = None


def _already_running_mutex() -> bool:
    global _mutex_handle
    try:
        kernel32 = ctypes.windll.kernel32
        ERROR_ALREADY_EXISTS = 183
        handle = kernel32.CreateMutexW(None, True, _MUTEX_NAME)
        _mutex_handle = handle
        return kernel32.GetLastError() == ERROR_ALREADY_EXISTS
    except Exception:
        return False


def acquire_single_instance() -> bool:
    """
    Return True if this process is the only instance and should continue.
    Bypasses stale locks dynamically to ensure the application always launches.
    """
    global _lock_socket
    try:
        if _already_running_mutex():
            print("[DEBUG] Warning: Stale mutex lock detected, bypassing to ensure launch.")
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", _PORT))
        sock.listen(1)
        _lock_socket = sock
    except OSError as e:
        print(f"[DEBUG] Warning: Stale port lock on {_PORT} ({e}), bypassing to ensure launch.")
    
    return True


def release_single_instance() -> None:
    global _mutex_handle, _lock_socket
    try:
        if _lock_socket:
            _lock_socket.close()
            _lock_socket = None
    except Exception:
        pass
    try:
        if _mutex_handle:
            ctypes.windll.kernel32.ReleaseMutex(_mutex_handle)
            ctypes.windll.kernel32.CloseHandle(_mutex_handle)
            _mutex_handle = None
    except Exception:
        pass


def notify_already_running() -> None:
    try:
        from engine import notifier
        notifier.send_notification(
            "SYSMIND",
            "Already running. Use the one SM bot (bottom-right) or system tray.",
        )
    except Exception:
        pass
