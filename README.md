# VocalFlow Windows Clone

Windows implementation of VocalFlow for the assignment.

## Project Structure

```
windows_clone/
├── .gitignore
├── LICENSE
├── README.md
├── main.py
├── requirements.txt
├── run.ps1
└── app/
		├── __init__.py
		├── app_controller.py
		├── audio_recorder.py
		├── config.py
		├── deepgram_service.py
		├── groq_service.py
		├── hotkey_manager.py
		├── text_injector.py
		└── ui.py
```

## Features

- Hold-to-record hotkey workflow (default: Right Alt)
- Real-time streaming transcription to Deepgram (`wss://api.deepgram.com/v1/listen`)
- Optional Groq post-processing:
	- Spelling correction
	- Grammar correction
	- Code-mix transliteration prompt
	- Translation prompt
- Text injection into the active input using clipboard paste (`Ctrl+V`)
- Balance panel showing:
	- Deepgram balance
	- Groq balance / billing status

## Assignment Requirement: Hardcoded Deepgram Key

Deepgram key is intentionally hardcoded in [app/config.py](app/config.py) as requested.

Update:

```python
DEEPGRAM_API_KEY = "PASTE_DEEPGRAM_KEY_HERE"
```

## Setup (Windows)

1. Create and activate a virtual env:

```powershell
cd windows_clone
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the app:

```powershell
python main.py
```

## ZIP Submission

From the repository root, package the Windows folder only:

```powershell
Get-ChildItem -Path .\windows_clone -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
if (Test-Path .\vocalflow-windows-clone.zip) { Remove-Item .\vocalflow-windows-clone.zip -Force }
Compress-Archive -Path .\windows_clone -DestinationPath .\vocalflow-windows-clone.zip
```

## Notes

- Keep the app window open while using the hotkey.
- If text injection does not work in a protected app, run the target app as administrator.
- Billing endpoints can vary by Groq account type; the app falls back to connectivity status if exact balance is unavailable.
