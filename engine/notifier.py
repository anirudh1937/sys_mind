"""Desktop notifications: plyer primary, win10toast fallback."""

from __future__ import annotations


def send_notification(title: str, message: str) -> None:
    try:
        from plyer import notification

        notification.notify(title=str(title), message=str(message), timeout=6)
        return
    except Exception:
        pass

    try:
        from win10toast import ToastNotifier

        ToastNotifier().show_toast(str(title), str(message), duration=6, threaded=True)
    except Exception:
        pass
