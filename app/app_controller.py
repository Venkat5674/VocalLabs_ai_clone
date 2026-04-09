from __future__ import annotations

import threading
from typing import Callable

from .audio_recorder import AudioRecorder
from .config import AppConfig
from .deepgram_service import DeepgramService, DeepgramStreamingSession
from .groq_service import GroqProcessingOptions, GroqService
from .hotkey_manager import HoldHotkeyManager
from .text_injector import TextInjector


class AppController:
    def __init__(
        self,
        config: AppConfig,
        set_status: Callable[[str], None],
        set_transcript: Callable[[str], None],
        set_balances: Callable[[str, str], None],
    ) -> None:
        self.config = config
        self.set_status = set_status
        self.set_transcript = set_transcript
        self.set_balances = set_balances

        self.recorder = AudioRecorder()
        self.text_injector = TextInjector()
        self.active_session: DeepgramStreamingSession | None = None
        self.is_recording = False
        self.lock = threading.Lock()

        self.hotkey_manager = HoldHotkeyManager(
            key_name=config.trigger_key,
            on_press_start=self.start_recording,
            on_release_stop=self.stop_recording_async,
        )

    def start(self) -> None:
        self.hotkey_manager.start()
        self.refresh_balances()
        self.set_status("Idle (hold trigger key to record)")

    def stop(self) -> None:
        self.hotkey_manager.stop()

    def refresh_balances(self) -> None:
        deepgram_balance = DeepgramService.get_balance(self.config.deepgram_api_key)
        groq_balance = GroqService.get_balance(self.config.groq_api_key)
        self.set_balances(deepgram_balance, groq_balance)

    def start_recording(self) -> None:
        with self.lock:
            if self.is_recording:
                return
            self.is_recording = True

        try:
            self.active_session = DeepgramStreamingSession(
                api_key=self.config.deepgram_api_key,
                model=self.config.deepgram_model,
                language=self.config.deepgram_language,
            )
            self.active_session.connect()
            self.recorder.start(lambda chunk: self.active_session and self.active_session.send_audio_chunk(chunk))
            self.set_status("Recording...")
        except Exception as exc:
            with self.lock:
                self.is_recording = False
            if self.active_session:
                self.active_session.close()
                self.active_session = None
            self.set_status(f"Failed to start recording: {exc}")

    def stop_recording_async(self) -> None:
        threading.Thread(target=self._stop_recording, daemon=True).start()

    def _stop_recording(self) -> None:
        with self.lock:
            if not self.is_recording:
                return
            self.is_recording = False

        self.set_status("Transcribing...")
        self.recorder.stop()

        session = self.active_session
        self.active_session = None

        transcript = ""
        if session is not None:
            transcript = session.finalize(timeout_seconds=3.0)

        if not transcript.strip():
            self.set_status("Idle (no speech detected)")
            return

        output_text = transcript
        options = GroqProcessingOptions(
            code_mix=self.config.code_mix,
            fix_spelling=self.config.enable_spelling,
            fix_grammar=self.config.enable_grammar,
            target_language=self.config.target_language,
        )

        if self.config.groq_api_key and self.config.groq_model and options.has_any_step:
            self.set_status("Post-processing with Groq...")
            output_text = GroqService.process_text(
                text=transcript,
                options=options,
                api_key=self.config.groq_api_key,
                model=self.config.groq_model,
            )

        self.text_injector.inject(output_text)
        self.set_transcript(output_text)
        self.set_status("Idle")
