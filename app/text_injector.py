from __future__ import annotations

import time

import pyperclip
from pynput.keyboard import Controller, Key


class TextInjector:
    def __init__(self) -> None:
        self.keyboard = Controller()

    def inject(self, text: str) -> None:
        if not text:
            return

        original_clipboard = None
        try:
            original_clipboard = pyperclip.paste()
        except Exception:
            original_clipboard = None

        pyperclip.copy(text)
        time.sleep(0.03)

        self.keyboard.press(Key.ctrl)
        self.keyboard.press("v")
        self.keyboard.release("v")
        self.keyboard.release(Key.ctrl)

        if original_clipboard is not None:
            time.sleep(0.03)
            pyperclip.copy(original_clipboard)
