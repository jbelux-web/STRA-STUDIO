# ASTRA STUDIO V4.7 — KAGURA-7 Production Assistant

ASTRA STUDIO is a local-first, Python-based production assistant for the **KAGURA-7** animated-series workflow. It coordinates specialized writing and pre-production agents through a local Ollama model and can inspect a local ComfyUI installation.

This repository contains the V4.7 source snapshot supplied by the project maintainer, with repository hygiene updates and documentation.

## Current capabilities

- Local web dashboard served at `http://127.0.0.1:8765`.
- Ollama health check and chat integration.
- Nine production roles: Anime Director, Script Writer, Storyboard Artist, Character Designer, Layout & Camera Director, Animation Director, Voice & Audio Director, ComfyUI Prompt Artist, and Continuity & QC.
- Episode deliverables written as Markdown files in a local `workspace/` folder.
- KAGURA-7 cast registry and character bible stored as JSON.
- Recursive discovery of external `SKILL.md` files.
- Optional ComfyUI status check at `http://127.0.0.1:8188`.

## Requirements

- Windows 10/11 (the included launcher is a `.bat` file; the Python app itself uses the standard library).
- Python 3.10 or newer recommended.
- [Ollama](https://ollama.com/) running locally.
- An Ollama model installed locally. The default configured model is `qwen3.5:4b`.
- Optional: ComfyUI running locally on port `8188`.

No Python packages from PyPI are required by the current application source; it uses Python standard-library modules.

## Run on Windows

1. Install Python and Ollama.
2. In PowerShell, confirm the model is available:

   ```powershell
   ollama list
   ```

3. If necessary, pull the default model:

   ```powershell
   ollama pull qwen3.5:4b
   ```

4. Extract this repository to a folder.
5. Double-click `Porneste_ASTRA_KAGURA7.bat`, or run:

   ```powershell
   python astra_studio.py
   ```

6. Open `http://127.0.0.1:8765` in your browser.

## Configuration

The app supports these environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `ASTRA_MODEL` | `qwen3.5:4b` | Ollama model name |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama API base URL |
| `COMFY_URL` | `http://127.0.0.1:8188` | ComfyUI API base URL |
| `ASTRA_SKILLS_PATH` | `E:\\skill` | External skills directory |

The bundled KAGURA-7 skill is under `skills/kagura7_builtin/`. External skills are optional.

## Project output

Generated episode packages are stored under `workspace/`. Runtime state is stored in `data/astra_kagura.db`. These folders are created automatically and are excluded from version control.

## Repository structure

```text
.
├── astra_studio.py
├── index.html
├── characters/
│   ├── KAGURA7_CAST_REGISTRY.json
│   └── KAGURA7_CHARACTER_BIBLE.json
├── skills/
│   └── kagura7_builtin/
│       ├── SKILL.md
│       ├── PROMPT_TEMPLATE_SCENE.md
│       └── modules/
├── Porneste_ASTRA_KAGURA7.bat
├── V4_7_CHANGELOG_RO.md
└── VISUAL_STYLE_BIBLE.md
```

## Known limitations in this snapshot

- This is a local prototype, not a hosted multi-user service.
- The HTTP server binds to `127.0.0.1` and currently has no authentication. Do not change the bind address or expose it to the public internet without adding authentication, request validation, and appropriate security controls.
- The current production pipeline generates planning and documentation. The ComfyUI integration in this snapshot is a connectivity/status check and prompt-writing workflow; it does not itself submit image-generation jobs.
- The app depends on a locally running Ollama service and an installed model.
- Automated test coverage is not yet included in this snapshot.

## Security and privacy

- Never commit API keys, passwords, private tokens, personal data, generated private materials, or local database files.
- Review all changes before pushing them to a public repository.
- Keep generated project output and local runtime data out of Git.
- The app is designed to listen on localhost only.

## License

A license has not yet been selected by the maintainer. Until a license is added, all rights are reserved by default. Choose and add an open-source license before describing this repository as open source or submitting it to an open-source eligibility program.
