import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

GENESIS_HASH = "0" * 64

class SmartAdaptLedger:
    """Local append-only hash chain; it is not a distributed-consensus blockchain."""
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _canonical(payload):
        return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)

    def _read_entries(self):
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as handle:
            return [json.loads(line) for line in handle if line.strip()]

    def append(self, record_type, payload):
        entries = self._read_entries()
        previous_hash = entries[-1]["record_hash"] if entries else GENESIS_HASH
        body = {
            "index": len(entries),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "record_type": record_type,
            "payload": payload,
            "previous_hash": previous_hash
        }
        digest = hashlib.sha256(self._canonical(body).encode("utf-8")).hexdigest()
        entry = {**body, "record_hash": digest}
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(self._canonical(entry) + "\n")
        return entry

    def verify(self):
        try:
            entries = self._read_entries()
            previous_hash = GENESIS_HASH
            for index, entry in enumerate(entries):
                if entry["index"] != index:
                    return False, f"Invalid index at ledger entry {index}"
                if entry["previous_hash"] != previous_hash:
                    return False, f"Broken previous-hash link at entry {index}"
                body = {key: entry[key] for key in (
                    "index", "timestamp_utc", "record_type", "payload", "previous_hash"
                )}
                digest = hashlib.sha256(self._canonical(body).encode("utf-8")).hexdigest()
                if digest != entry["record_hash"]:
                    return False, f"Hash mismatch at entry {index}"
                previous_hash = entry["record_hash"]
            return True, f"Verified {len(entries)} ledger entries"
        except Exception as exc:
            return False, f"Ledger verification error: {exc}"

    def count(self):
        return len(self._read_entries())
