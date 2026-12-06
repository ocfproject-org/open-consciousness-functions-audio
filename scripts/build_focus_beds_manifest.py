#!/usr/bin/env python3
"""Verify exact receipts and build the versioned Focus bed inventory."""
import argparse
import json
from pathlib import Path
import re

from render_focus_beds import digest, FARFIELD_COMMIT, OVERLAP, PERIOD, RATE, SEED, SOURCES

PRESET_HASHES = {
    10: "eb8ff64ec1a1334cd2f37a71f322cdc52566802723d4be4e9d9fdc8f6f7b4904",
    11: "461e46db3a21ff0035e34e1dd03184e4e5dab3224946cf0e598f09434ab70bd3",
    12: "4b46f9358300c625873f655398b74dedcca9c46fdc3b5ba3b38576407d93f313",
    15: "72e157e793b2cb3c1d88bec481663e1fdcb098e6b7cc5fe9ca9832d029dd21bc",
    21: "8a72915e758c3f3931cce2e9d213d20a8d089ca62ab53ee899c381334faee723",
}


def collect(folder, tag):
    if not re.fullmatch(r"focus-beds-\d+\.\d+\.\d+", tag):
        raise ValueError("Use a separate Focus bed tag")
    beds = []
    for focus, (preset, index) in SOURCES.items():
        f = folder / f"ocf-focus-{focus}-farfield.flac"
        r = f.with_suffix(".json")
        if f.is_symlink() or r.is_symlink():
            raise ValueError("Candidate files cannot be symlinks")
        info = json.loads(r.read_text())
        expected = {
            "focus": focus, "file": f.name, "seconds": PERIOD, "sample_rate": RATE,
            "channels": 2, "frames": PERIOD * RATE, "bytes": f.stat().st_size,
            "sha256": digest(f), "engine_commit": FARFIELD_COMMIT,
            "preset": f"{preset}.yaml", "preset_sha256": PRESET_HASHES[focus],
            "hold_segment_index": index, "seed": SEED, "overlap_seconds": OVERLAP,
        }
        if any(info.get(key) != value for key, value in expected.items()):
            raise ValueError(f"Receipt does not match the verified asset: {f.name}")
        if not (0 < expected["bytes"] < 2_000_000_000):
            raise ValueError(f"Invalid asset size: {f.name}")
        q = info["quality"]
        if not (.001 < q["peak"] <= .8 and q["stereo_difference_rms"] > 0
                and .35 <= q["blend_rms_ratio_min"] <= q["blend_rms_ratio_max"] <= 2.2
                and len(q["seam_delta"]) == len(q["nearby_delta_p99"]) == 2
                and all(0 <= jump <= local * 1.25 + 1e-6
                        for jump, local in zip(q["seam_delta"], q["nearby_delta_p99"]))):
            raise ValueError(f"Seam or stereo quality failed: {f.name}")
        beds.append({**expected, "quality": q})
    return {"schema": 1, "tag": tag, "beds": beds}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--tag", default="focus-beds-0.3.0")
    args = parser.parse_args()
    manifest = collect(args.folder, args.tag)
    (args.folder / "focus-beds.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (args.folder / "SHA256SUMS.txt").write_text(
        "".join(f"{entry['sha256']}  {entry['file']}\n" for entry in manifest["beds"])
    )


if __name__ == "__main__":
    main()
