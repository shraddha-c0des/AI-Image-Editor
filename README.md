# AI Image Editor

A prompt-driven AI image editor. Upload an image, describe the edit in plain
English, get the edited image back.

> Package is named `relight/` for historical reasons — the app started as an
> IC-Light relighting clone and was pivoted to a generic editor.

## Stack

- **uv** — dependency + venv management
- **Streamlit** — UI
- **dependency-injector** — service wiring
- **google-genai** — Gemini 2.5 Flash Image (Nano Banana) for image editing

## Setup

### macOS / Linux (with uv)

```bash
uv sync
cp .env.example .env
# fill in GEMINI_API_KEY
uv run streamlit run app.py
```

### Windows (plain pip, no uv)

Open **PowerShell** in the project folder:

```powershell
# 1. create a virtualenv (needs Python 3.11+ from python.org)
python -m venv .venv

# 2. activate it
.venv\Scripts\Activate.ps1
# if blocked, run once: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

# 3. install dependencies
pip install -r requirements.txt

# 4. create .env and fill in your Gemini key
copy .env.example .env
notepad .env
# set:  GEMINI_API_KEY=<your key from https://aistudio.google.com/apikey>

# 5. run the app
streamlit run app.py
```

Then open http://localhost:8501.

**Re-running later:** just `.venv\Scripts\Activate.ps1` then `streamlit run app.py`.

**Smoke test on Windows:**
```powershell
$env:PYTHONPATH = "."
python scripts\smoke_edit.py data\uploads\<any-image>.png
```

## Usage

1. Drop any image in the sidebar.
2. Type the edit you want — examples:
   - `change the lighting to warm sunset from the left`
   - `replace the background with a beach at golden hour`
   - `make it black and white, cinematic contrast`
   - `add falling snow`
3. Click **Edit image**. Result appears next to the original with a download
   button.

Every prompt is auto-wrapped with a guardrail that asks the model to preserve
identity, pose, framing, and aspect ratio. See the "Final prompt sent to the
model" expander for the full text.

## Project layout

```
relight/
  config.py            # pydantic-settings Settings (Gemini key + model)
  containers.py        # dependency-injector Container
  domain/models.py     # EditRequest, EditResult
  services/
    storage.py         # LocalStorage (uploads/outputs)
    prompt.py          # PromptBuilder (wraps user prompt with guardrail)
    edit.py            # ImageEditService (orchestrator)
  providers/
    base.py            # ImageEditProvider Protocol
    gemini.py          # GeminiProvider (gemini-2.5-flash-image)
  ui/
    components.py      # sidebar, upload, result view, CSS
    pages.py           # page layout
    setup_help.py      # friendly error screen when .env missing
app.py                 # Streamlit entry point
scripts/smoke_edit.py  # end-to-end smoke test against the real API
data/uploads/          # originals (gitignored)
data/outputs/          # edited (gitignored)
```

## Smoke test

```bash
PYTHONPATH=. uv run python scripts/smoke_edit.py data/uploads/<any-image>.png
```

Runs three diverse prompts end-to-end, prints pass/fail + latency, saves
outputs to `data/outputs/`.
