"""Fail early when app-facing English data and the staged locale snapshot disagree."""
import argparse
import hashlib
from pathlib import Path

RELEASE_INPUTS = (
    "catalog.json", "documentation-index.json", "source.json",
    "assets/data/smart-play/registry.json",
)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for data in iter(lambda: f.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def verify_shared_inputs(official: Path, stage: Path) -> dict[str, str]:
    matching = {}
    for relative in RELEASE_INPUTS:
        current = official / relative
        staged = stage / relative
        if not current.is_file() or not staged.is_file():
            raise ValueError(
                f"Missing app input {relative}; build the English candidate and "
                "refresh the paired locale staging receipt before publishing."
            )
        current_sha = digest(current)
        staged_sha = digest(staged)
        if current_sha != staged_sha:
            raise ValueError(
                f"App input differs at {relative} (English {current_sha[:12]}, "
                f"staged {staged_sha[:12]}); rebuild the locale staging site "
                "against this English candidate and update its verified pin."
            )
        matching[relative] = current_sha
    return matching


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("official", type=Path)
    parser.add_argument("stage", type=Path)
    args = parser.parse_args()
    for path, sha in verify_shared_inputs(args.official, args.stage).items():
        print(f"{sha}  {path}")
