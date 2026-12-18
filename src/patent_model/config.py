from dataclasses import dataclass
from pathlib import Path

@dataclass
class Settings:
    random_seed: int = 42
    training_samples: int = 2400
    base_detection_threshold: float = 0.62
    retrain_every: int = 30
    ledger_path: Path = Path("data/runtime/ledger.jsonl")
    output_dir: Path = Path("data/runtime")

    def ensure_dirs(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
