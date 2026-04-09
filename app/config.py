from dataclasses import dataclass

# Assignment requirement: Deepgram key is intentionally hardcoded in config.
# Replace this with your test key before running.
DEEPGRAM_API_KEY = "946d677b104bcf03040fc14af5bed9f25451a6fa"

DEFAULT_DEEPGRAM_MODEL = "nova-3-general"
DEFAULT_DEEPGRAM_LANGUAGE = "en-US"
DEFAULT_TRIGGER_KEY = "alt_r"
DEFAULT_GROQ_MODEL = ""


@dataclass
class AppConfig:
    deepgram_api_key: str = DEEPGRAM_API_KEY
    deepgram_model: str = DEFAULT_DEEPGRAM_MODEL
    deepgram_language: str = DEFAULT_DEEPGRAM_LANGUAGE
    trigger_key: str = DEFAULT_TRIGGER_KEY
    groq_api_key: str = ""
    groq_model: str = DEFAULT_GROQ_MODEL
    enable_spelling: bool = False
    enable_grammar: bool = False
    code_mix: str = ""
    target_language: str = ""
