import importlib.util
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent / "marketmate-ai"
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

spec = importlib.util.spec_from_file_location("marketmate_app", PROJECT_DIR / "app.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

app = module.app

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
