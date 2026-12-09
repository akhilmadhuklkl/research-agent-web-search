import json
from pathlib import Path

from backend.services.run_artifact_store import RunArtifactStore
from src.config import Settings


def test_artifact_store_writes_inspectable_json(tmp_path: Path) -> None:
    path = RunArtifactStore(Settings(None, None, "test", 5, 6, 1000, tmp_path)).save(
        "A research question", {"queries": ["focused query"], "evidence": []}
    )
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert path.suffix == ".json"
    assert payload["queries"] == ["focused query"]
