# Security notes

ASTRA STUDIO is a local prototype. The built-in HTTP server binds to `127.0.0.1` and has no authentication.

- Do not expose the server to a LAN or the public internet.
- Do not store credentials in source files or commit `.env` files.
- Treat prompts, generated files, and local model outputs as potentially sensitive.
- Report security concerns privately to the repository maintainer rather than publishing exploit details.
