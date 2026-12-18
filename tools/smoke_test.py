from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
compile((root / "astra_studio.py").read_text(encoding="utf-8"), "astra_studio.py", "exec")

for path in (root / "characters").glob("*.json"):
    json.loads(path.read_text(encoding="utf-8"))

print("ASTRA STUDIO smoke test passed: Python syntax and character JSON are valid.")
