import hashlib
import json
from pathlib import Path
from typing import Dict, List, Tuple


class IngestionTracker:
    """Tracks which source files have already been ingested."""

    def __init__(self, path: str = "database/ingested_files.json"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.files: Dict[str, str] = {}
        self._load()

    def _load(self):
        if not self.path.exists():
            self.files = {}
            return

        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            self.files = payload.get("files", {}) if isinstance(payload, dict) else {}
        except Exception:
            self.files = {}

    def _save(self):
        self.path.write_text(json.dumps({"files": self.files}, indent=2), encoding="utf-8")

    def _resolve(self, path: str) -> str:
        return str(Path(path).resolve())

    def _hash_file(self, path: str) -> str:
        hasher = hashlib.sha256()
        with open(path, "rb") as file_obj:
            for chunk in iter(lambda: file_obj.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def get_paths_to_ingest(self, paths: List[str]) -> List[Tuple[str, str]]:
        pending = []

        for path in sorted(paths):
            resolved = self._resolve(path)
            checksum = self._hash_file(resolved)
            existing_checksum = self.files.get(resolved)

            if existing_checksum != checksum:
                pending.append((resolved, checksum))

        return pending

    def mark_ingested(self, path: str, checksum: str):
        resolved = self._resolve(path)
        self.files[resolved] = checksum
        self._save()
