"""Simple file-based checkpoint for resume support."""

from constants import CHECKPOINT_FILE
from logger import log


def load() -> set[str]:
    """Return the set of MPNs already processed in a previous run."""
    if CHECKPOINT_FILE.exists():
        done = set(CHECKPOINT_FILE.read_text(encoding="utf-8").splitlines())
        log.info(f"Resuming — {len(done)} MPNs already processed.")
        return done
    return set()


def save(mpn: str) -> None:
    """Append *mpn* to the checkpoint file."""
    with CHECKPOINT_FILE.open("a", encoding="utf-8") as f:
        f.write(mpn + "\n")


def clear() -> None:
    """Delete the checkpoint file after a successful run."""
    if CHECKPOINT_FILE.exists():
        CHECKPOINT_FILE.unlink()
        log.info("Checkpoint cleared.")