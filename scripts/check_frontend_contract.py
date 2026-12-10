"""Check that frontend API endpoint references exist in the FastAPI contract."""

import re
import sys
from pathlib import Path

from fastapi.openapi.utils import get_openapi

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.main import app

API_CLIENT = PROJECT_ROOT / "frontend" / "src" / "api.ts"
ENDPOINT_PATTERN = re.compile(r'\$\{API_BASE_URL\}(/api/[A-Za-z0-9_/${}.-]+)')


def main() -> None:
    schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
    backend_paths = set(schema["paths"])
    frontend_paths = {match.replace("${runId}", "{run_id}") for match in ENDPOINT_PATTERN.findall(API_CLIENT.read_text(encoding="utf-8"))}
    missing = sorted(path for path in frontend_paths if path not in backend_paths)
    if missing:
        raise SystemExit(f"Frontend references missing backend API paths: {', '.join(missing)}")
    print(f"Frontend contract check passed for {len(frontend_paths)} API paths.")


if __name__ == "__main__":
    main()
