<!-- AI agent instructions for contributing to the AI Humanizer project -->
# AI Humanizer — Copilot Instructions

Summary
- Short: This repo rewrites AI-generated text to appear human. Backend is a FastAPI service that calls DeepSeek; frontend is a Next.js UI. Training scripts fine-tune a small T5 model under `training/`.

Quick architecture
- Backend: `backend/main.py` exposes endpoints: `POST /api/humanize` (body: `{ "text": "...", "mode": "Basic|Advanced" }`) and `GET /health`.
- Core engine: `backend/core/humanizer.py` — two modes: `Basic` (rule-based, no external API) and `Advanced` (multi-pass DeepSeek API calls). Citations and UK conversion are handled by `backend/core/citation_protector.py` and `backend/core/uk_converter.py`.
- Frontend: `frontend/` is a Next.js app (dev port 3000) that calls the backend at `http://localhost:8000/api/humanize`.
- Training: `training/data_loader.py` prepares a CSV and `training/train.py` fine-tunes a `t5-small` model and saves to `backend/models/`.

Developer workflows & commands
- Backend dev (from repo root):
  - Install: `cd backend && pip install -r requirements.txt`
  - Run: `python main.py` (starts uvicorn on `:8000`, reload on change)
  - Env: put `DEEPSEEK_API_KEY=sk-...` in `backend/.env`. The backend loads `backend/.env` explicitly.
- Frontend dev:
  - `cd frontend && npm install && npm run dev` (localhost:3000)
- Training / data:
  - Create dataset: `python training/data_loader.py` -> produces `training/humanization_dataset.csv`
  - Train: `python training/train.py` (saves to `./backend/models/humanizer_t5` then `humanizer_final`)

Project-specific patterns and gotchas
- DeepSeek is the production inference path: check `humanizer._api_call` for headers/payload, 30s timeout, and `temperature`/`top_p`/penalties used. Changing defaults affects cost/quality. Keep token limits (`max_tokens=1024`) in mind.
- Citation protection: `citation_protector.protect()` replaces citations with placeholders before rewriting; always restore with `citation_protector.restore()` to avoid mangling citations. If editing humanizer flows, preserve that protect→rewrite→restore sequence.
- UK conversion: `uk_converter.convert()` is simple token-based replacement; changes here have global effect on output spelling.
- Local model switch: `AIHumanizer.__init__` has `use_local_model` (currently forced False). To enable local models: ensure `backend/models/humanizer_final` exists, implement/enable `_load_local_model()` call and set `use_local_model=True` and `local_model_path` appropriately.
- Logging: the project uses `print()` statements for runtime diagnostics (no structured logger). Be conservative when changing them; tests and CI may rely on stdout messages.

Examples (useful edits)
- To test Basic mode quickly: call POST `/api/humanize` with `{ "text": "Furthermore, this demonstrates...", "mode": "Basic" }` and inspect replaced transitions in `humanizer._single_pass_humanize`.
- To add a new API prompt pass: modify `_zero_detection_humanize()` and add a new `_api_call` invocation; keep temp/top_p consistent with existing passes.

What to avoid
- Do not commit `backend/.env` or API keys. `.gitignore` should include `backend/.env` (README documents this).
- Don't remove citation protect/restore steps — they are essential for academic text correctness.

Where tests & examples live
- `test_local_model.py` references `core.humanizer` for local model testing.
- Backend integration tests (if added) should call the running FastAPI instance at `:8000`.

Key files to inspect when making changes
- Backend entry: `backend/main.py`
- Humanizer engine: `backend/core/humanizer.py`
- Citation protection: `backend/core/citation_protector.py`
- UK conversion: `backend/core/uk_converter.py`
- Training: `training/data_loader.py`, `training/train.py`
- Frontend: `frontend/app/page.tsx` (UI that calls the API)

If something is unclear
- Ask for the specific file and desired behavior. I will run the backend locally and produce sample requests/outputs to validate changes.

— End of file
