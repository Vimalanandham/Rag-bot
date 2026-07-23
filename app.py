from pathlib import Path
import sys

# Ensure local package import from src when running this script.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from medical_rag_bot.web import app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
