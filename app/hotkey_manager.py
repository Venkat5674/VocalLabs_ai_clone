from __future__ import annotations

from typing import Callable

from pynput import keyboard


class HoldHotkeyManager:
    KEY_MAP = {
        "alt_r": keyboard.Key.alt_r,
        "alt_l": keyboard.Key.alt_l,
        "ctrl_r": keyboard.Key.ctrl_r,
        "ctrl_l": keyboard.Key.ctrl_l,
        "shift_r": keyboard.Key.shift_r,
        "shift_l": keyboard.Key.shift_l,
    }

    def __init__(
        self,
        key_name: str,
        on_press_start: Callable[[], None],
        on_release_stop: Callable[[], None],
    ) -> None:
        self.key_name = key_name
        self.target_key = self.KEY_MAP.get(key_name, keyboard.Key.alt_r)
        self.on_press_start = on_press_start
        self.on_release_stop = on_release_stop
        self.listener: keyboard.Listener | None = None
        self.is_down = False

    def start(self) -> None:
        if self.listener is not None:
            return
        self.listener = keyboard.Listener(on_press=self._on_press, on_release=self._on_release)
        self.listener.start()

    def stop(self) -> None:
        if self.listener is not None:
            self.listener.stop()
            self.listener = None

    def _on_press(self, key) -> None:
        if key == self.target_key and not self.is_down:
            self.is_down = True
            self.on_press_start()

    def _on_release(self, key) -> None:
        if key == self.target_key and self.is_down:
            self.is_down = False
            self.on_release_stop()
