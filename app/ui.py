from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .app_controller import AppController
from .config import AppConfig
from .deepgram_service import DeepgramService
from .groq_service import GroqService


class VocalFlowWindow:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("VocalFlow Windows Clone")
        self.root.geometry("760x600")

        self.config = AppConfig()

        self.status_var = tk.StringVar(value="Starting...")
        self.deepgram_balance_var = tk.StringVar(value="-")
        self.groq_balance_var = tk.StringVar(value="-")
        self.last_transcript_var = tk.StringVar(value="")

        self.deepgram_model_var = tk.StringVar(value=self.config.deepgram_model)
        self.deepgram_language_var = tk.StringVar(value=self.config.deepgram_language)
        self.groq_key_var = tk.StringVar(value=self.config.groq_api_key)
        self.groq_model_var = tk.StringVar(value=self.config.groq_model)
        self.spelling_var = tk.BooleanVar(value=self.config.enable_spelling)
        self.grammar_var = tk.BooleanVar(value=self.config.enable_grammar)
        self.code_mix_var = tk.StringVar(value=self.config.code_mix)
        self.target_language_var = tk.StringVar(value=self.config.target_language)

        self.deepgram_models: list[str] = [self.config.deepgram_model]
        self.groq_models: list[str] = []

        self.controller = AppController(
            config=self.config,
            set_status=self._set_status,
            set_transcript=self._set_transcript,
            set_balances=self._set_balances,
        )

        self._build_ui()
        self._bind_events()
        self.controller.start()

    def _build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(container, text="VocalFlow Assignment Build (Windows)", font=("Segoe UI", 14, "bold"))
        title.pack(anchor=tk.W)

        subtitle = ttk.Label(
            container,
            text="Hold Right Alt to record. Release to transcribe and inject text.",
        )
        subtitle.pack(anchor=tk.W, pady=(0, 12))

        status_frame = ttk.LabelFrame(container, text="Runtime")
        status_frame.pack(fill=tk.X, pady=6)
        ttk.Label(status_frame, textvariable=self.status_var).pack(anchor=tk.W, padx=10, pady=8)

        balance_frame = ttk.LabelFrame(container, text="API Balances")
        balance_frame.pack(fill=tk.X, pady=6)
        ttk.Label(balance_frame, text="Deepgram:").grid(row=0, column=0, padx=8, pady=6, sticky=tk.W)
        ttk.Label(balance_frame, textvariable=self.deepgram_balance_var).grid(row=0, column=1, padx=8, pady=6, sticky=tk.W)
        ttk.Label(balance_frame, text="Groq:").grid(row=1, column=0, padx=8, pady=6, sticky=tk.W)
        ttk.Label(balance_frame, textvariable=self.groq_balance_var).grid(row=1, column=1, padx=8, pady=6, sticky=tk.W)
        ttk.Button(balance_frame, text="Refresh Balances", command=self._refresh_balances).grid(
            row=0, column=2, rowspan=2, padx=12, pady=6, sticky=tk.E
        )

        deepgram_frame = ttk.LabelFrame(container, text="Deepgram")
        deepgram_frame.pack(fill=tk.X, pady=6)
        ttk.Label(deepgram_frame, text="API key location:").grid(row=0, column=0, padx=8, pady=6, sticky=tk.W)
        ttk.Label(deepgram_frame, text="app/config.py (hardcoded by assignment)").grid(
            row=0, column=1, padx=8, pady=6, sticky=tk.W
        )
        ttk.Label(deepgram_frame, text="Model:").grid(row=1, column=0, padx=8, pady=6, sticky=tk.W)
        self.deepgram_model_combo = ttk.Combobox(
            deepgram_frame,
            textvariable=self.deepgram_model_var,
            values=self.deepgram_models,
            width=42,
        )
        self.deepgram_model_combo.grid(row=1, column=1, padx=8, pady=6, sticky=tk.W)
        ttk.Label(deepgram_frame, text="Language:").grid(row=2, column=0, padx=8, pady=6, sticky=tk.W)
        ttk.Entry(deepgram_frame, textvariable=self.deepgram_language_var, width=45).grid(
            row=2, column=1, padx=8, pady=6, sticky=tk.W
        )
        ttk.Button(deepgram_frame, text="Fetch Models", command=self._fetch_deepgram_models).grid(
            row=1, column=2, rowspan=2, padx=12, pady=6, sticky=tk.E
        )

        groq_frame = ttk.LabelFrame(container, text="Groq")
        groq_frame.pack(fill=tk.X, pady=6)
        ttk.Label(groq_frame, text="Groq API key:").grid(row=0, column=0, padx=8, pady=6, sticky=tk.W)
        ttk.Entry(groq_frame, textvariable=self.groq_key_var, width=45, show="*").grid(
            row=0, column=1, padx=8, pady=6, sticky=tk.W
        )
        ttk.Label(groq_frame, text="Groq model:").grid(row=1, column=0, padx=8, pady=6, sticky=tk.W)
        self.groq_model_combo = ttk.Combobox(groq_frame, textvariable=self.groq_model_var, values=self.groq_models, width=42)
        self.groq_model_combo.grid(row=1, column=1, padx=8, pady=6, sticky=tk.W)
        ttk.Button(groq_frame, text="Fetch Models", command=self._fetch_groq_models).grid(
            row=0, column=2, rowspan=2, padx=12, pady=6, sticky=tk.E
        )

        features_frame = ttk.LabelFrame(container, text="Post-processing")
        features_frame.pack(fill=tk.X, pady=6)
        ttk.Checkbutton(features_frame, text="Spelling Correction", variable=self.spelling_var).grid(
            row=0, column=0, padx=8, pady=6, sticky=tk.W
        )
        ttk.Checkbutton(features_frame, text="Grammar Correction", variable=self.grammar_var).grid(
            row=0, column=1, padx=8, pady=6, sticky=tk.W
        )
        ttk.Label(features_frame, text="Code Mix (optional):").grid(row=1, column=0, padx=8, pady=6, sticky=tk.W)
        ttk.Entry(features_frame, textvariable=self.code_mix_var, width=28).grid(row=1, column=1, padx=8, pady=6, sticky=tk.W)
        ttk.Label(features_frame, text="Target language (optional):").grid(row=1, column=2, padx=8, pady=6, sticky=tk.W)
        ttk.Entry(features_frame, textvariable=self.target_language_var, width=28).grid(
            row=1, column=3, padx=8, pady=6, sticky=tk.W
        )

        ttk.Button(container, text="Apply Settings", command=self._apply_settings).pack(anchor=tk.W, pady=(8, 8))

        transcript_frame = ttk.LabelFrame(container, text="Last Transcript")
        transcript_frame.pack(fill=tk.BOTH, expand=True, pady=6)
        ttk.Label(transcript_frame, textvariable=self.last_transcript_var, wraplength=700, justify=tk.LEFT).pack(
            anchor=tk.W, padx=10, pady=10
        )

    def _bind_events(self) -> None:
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _set_status(self, text: str) -> None:
        self.root.after(0, lambda: self.status_var.set(text))

    def _set_transcript(self, text: str) -> None:
        self.root.after(0, lambda: self.last_transcript_var.set(text))

    def _set_balances(self, deepgram_balance: str, groq_balance: str) -> None:
        self.root.after(0, lambda: self.deepgram_balance_var.set(deepgram_balance))
        self.root.after(0, lambda: self.groq_balance_var.set(groq_balance))

    def _apply_settings(self) -> None:
        self.config.deepgram_model = self.deepgram_model_var.get().strip() or self.config.deepgram_model
        self.config.deepgram_language = self.deepgram_language_var.get().strip() or "en-US"
        self.config.groq_api_key = self.groq_key_var.get().strip()
        self.config.groq_model = self.groq_model_var.get().strip()
        self.config.enable_spelling = self.spelling_var.get()
        self.config.enable_grammar = self.grammar_var.get()
        self.config.code_mix = self.code_mix_var.get().strip()
        self.config.target_language = self.target_language_var.get().strip()
        self._set_status("Settings applied")

    def _refresh_balances(self) -> None:
        self._apply_settings()
        self.controller.refresh_balances()

    def _fetch_deepgram_models(self) -> None:
        self._set_status("Fetching Deepgram models...")
        try:
            models = DeepgramService.fetch_models(self.config.deepgram_api_key)
            self.deepgram_models = [model.canonical_name for model in models] or [self.config.deepgram_model]
            self.deepgram_model_combo["values"] = self.deepgram_models
            if self.deepgram_models:
                self.deepgram_model_var.set(self.deepgram_models[0])
            self._set_status("Deepgram models loaded")
        except Exception as exc:
            self._set_status(f"Failed to fetch Deepgram models: {exc}")

    def _fetch_groq_models(self) -> None:
        self._apply_settings()
        self._set_status("Fetching Groq models...")
        try:
            models = GroqService.fetch_models(self.config.groq_api_key)
            self.groq_models = [model.model_id for model in models]
            self.groq_model_combo["values"] = self.groq_models
            if self.groq_models:
                self.groq_model_var.set(self.groq_models[0])
            self._set_status("Groq models loaded")
        except Exception as exc:
            self._set_status(f"Failed to fetch Groq models: {exc}")

    def _on_close(self) -> None:
        self.controller.stop()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()
