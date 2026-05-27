"""System tray icon (24/7 presence)."""

from __future__ import annotations

import os
import threading
from typing import Callable

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ICON_PATH = os.path.join(_PROJECT_ROOT, "assets", "sysmind_icon.png")


def _ensure_icon() -> str:
    try:
        os.makedirs(os.path.dirname(_ICON_PATH), exist_ok=True)
        from PIL import Image, ImageDraw

        img = Image.new("RGBA", (64, 64), (15, 23, 42, 255))
        draw = ImageDraw.Draw(img)
        # Mini robot for tray
        draw.rectangle((18, 22, 46, 48), fill=(100, 116, 139, 255), outline=(148, 163, 184, 255))
        draw.rectangle((20, 28, 44, 36), fill=(51, 65, 85, 255))
        draw.ellipse((24, 30, 32, 38), fill=(74, 222, 128, 255))
        draw.ellipse((36, 30, 44, 38), fill=(74, 222, 128, 255))
        draw.rectangle((28, 40, 36, 44), fill=(30, 41, 59, 255))
        draw.rectangle((28, 48, 36, 54), fill=(71, 85, 105, 255))
        draw.ellipse((30, 50, 34, 54), fill=(56, 189, 248, 255))
        draw.line((32, 14, 32, 22), fill=(148, 163, 184, 255), width=2)
        draw.ellipse((28, 8, 36, 16), fill=(74, 222, 128, 255))
        img.save(_ICON_PATH)
    except Exception:
        pass
    return _ICON_PATH


def start_tray(
    *,
    on_show: Callable[[], None],
    on_open_pa: Callable[[], None],
    on_quit: Callable[[], None],
    on_growth: Callable[[], None] | None = None,
) -> threading.Thread | None:
    """Run pystray in a background thread."""

    def run() -> None:
        try:
            import pystray
            from PIL import Image

            path = _ensure_icon()
            image = Image.open(path) if os.path.isfile(path) else Image.new("RGB", (64, 64), (37, 99, 235))

            def show(_icon: object, _item: object) -> None:
                on_show()

            def pa(_icon: object, _item: object) -> None:
                on_open_pa()

            def growth(_icon: object, _item: object) -> None:
                if on_growth:
                    on_growth()

            def quit_app(icon: object, _item: object) -> None:
                try:
                    icon.stop()
                except Exception:
                    pass
                on_quit()

            items = [
                pystray.MenuItem("Open SysMind", show, default=True),
                pystray.MenuItem("PA Chat", pa),
            ]
            if on_growth:
                items.append(pystray.MenuItem("AI Growth Coach", growth))
            items.extend(
                [
                    pystray.Menu.SEPARATOR,
                    pystray.MenuItem("Quit SysMind", quit_app),
                ]
            )
            menu = pystray.Menu(*items)
            icon = pystray.Icon("SysMind", image, "SysMind PA — running", menu)
            icon.run()
        except Exception as e:
            import traceback
            print("Error running System Tray Icon:")
            traceback.print_exc()

    t = threading.Thread(target=run, name="sysmind-tray", daemon=True)
    t.start()
    return t
