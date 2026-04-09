from __future__ import annotations

from typing import Callable, Optional

import sounddevice as sd


class AudioRecorder:
    def __init__(self) -> None:
        self.stream: Optional[sd.RawInputStream] = None
        self.on_chunk: Optional[Callable[[bytes], None]] = None
        self.is_recording = False

    def start(self, on_chunk: Callable[[bytes], None]) -> None:
        if self.is_recording:
            return

        self.on_chunk = on_chunk
        self.stream = sd.RawInputStream(
            samplerate=16000,
            channels=1,
            dtype="int16",
            blocksize=3200,
            callback=self._audio_callback,
        )
        self.stream.start()
        self.is_recording = True

    def _audio_callback(self, indata, frames, time_info, status) -> None:
        _ = frames, time_info, status
        if not self.is_recording or self.on_chunk is None:
            return
        self.on_chunk(bytes(indata))

    def stop(self) -> None:
        self.is_recording = False
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None
