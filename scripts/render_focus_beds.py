#!/usr/bin/env python3
"""Render lossless circular hold beds from public Farfield source and presets."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

SOURCES = {10: ("focus-10", 2), 11: ("focus-11-gamma-theta-pink", 0),
           12: ("focus-12", 2), 15: ("focus-15", 4), 21: ("focus-21", 4)}
FARFIELD_COMMIT = "019fb804f3b274359e13e8cc9ca3b8fcaf9701f3"
RATE, PERIOD, OVERLAP, SEED = 48000, 1200, 12, 90210
CHUNK = 65536


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def hold(raw, focus, index, duration):
    if raw["sample_rate"] != RATE:
        raise ValueError("Unexpected preset sample rate")
    segment = dict(raw["segments"][index])
    segment["duration"] = duration
    segment.pop("overlap", None)
    return {
        "name": f"ocf-focus-{focus}-farfield", "fidelity": "original",
        "sample_rate": RATE, "defaults": raw.get("defaults", {}),
        "output": {"edge_fade_s": 0.0}, "segments": [segment], "emerge": False,
    }


def ring_edges(audio, frames, overlap):
    """Start at the next source frame after the last sample of the period."""
    if len(audio) != frames + overlap or frames < 2 * overlap or overlap < 2:
        raise ValueError("Invalid loop geometry")
    x = np.linspace(0, math.pi / 2, overlap)[:, None]
    return audio[frames:] * np.cos(x) + audio[:overlap] * np.sin(x)


def stats(path, expected, overlap):
    sums = np.zeros(2)
    delta = peak = 0.
    windows = []
    with sf.SoundFile(path) as stream:
        if (stream.samplerate, stream.channels, len(stream), stream.format,
                stream.subtype) != (RATE, 2, expected, "FLAC", "PCM_24"):
            raise ValueError("Invalid stereo FLAC metadata")
        front = stream.read(overlap, always_2d=True, dtype="float64")
        stream.seek(expected - overlap)
        end = stream.read(overlap, always_2d=True, dtype="float64")
        stream.seek(0)
        for block in stream.blocks(blocksize=RATE, dtype="float64", always_2d=True):
            if not np.isfinite(block).all():
                raise ValueError("Non-finite audio")
            per_ear = np.sum(block * block, axis=0)
            sums += per_ear
            delta += float(np.sum((block[:, 0] - block[:, 1]) ** 2))
            peak = max(peak, float(np.max(np.abs(block))))
            windows.append(np.sqrt(per_ear / len(block)))
    if peak <= .001 or peak > .8 or np.any(sums <= 0) or delta <= 0:
        raise ValueError("Silent, flattened or excessively loud bed")
    differences = np.abs(np.diff(np.concatenate([end, front]), axis=0))
    seam = differences[overlap - 1]
    reference = np.quantile(np.delete(differences, overlap - 1, axis=0), .99, axis=0)
    if np.any(seam > reference * 1.25 + 1e-6):
        raise ValueError(f"Loop join sample jump: {seam}, nearby p99 {reference}")
    n = max(1, math.ceil(overlap / RATE))
    typical = np.median(windows[n:], axis=0)
    ratios = np.asarray(windows[:n]) / typical
    if not np.isfinite(ratios).all() or ratios.min() < .35 or ratios.max() > 2.2:
        raise ValueError(f"Loop blend RMS dip/swell: {ratios.min()}–{ratios.max()}")
    return {
        "peak": peak, "rms": np.sqrt(sums / expected).tolist(),
        "stereo_difference_rms": float(np.sqrt(delta / expected)),
        "seam_delta": seam.tolist(), "nearby_delta_p99": reference.tolist(),
        "blend_rms_ratio_min": float(ratios.min()),
        "blend_rms_ratio_max": float(ratios.max()),
    }


def render(focus, inputs, folder, seconds, crossfade):
    from farfield.render import render_timeline
    from farfield.session import load_session_dict
    from farfield.timeline import resolve

    preset, index = SOURCES[focus]
    original = inputs / f"{preset}.yaml"
    output = folder / f"ocf-focus-{focus}-farfield.flac"
    tmp = output.with_suffix(".flac.part")
    receipt = output.with_suffix(".json")
    if output.exists() or receipt.exists():
        raise FileExistsError(output)
    raw = yaml.safe_load(original.read_text())
    period, overlap = seconds * RATE, crossfade * RATE
    adapted = hold(raw, focus, index, seconds + crossfade)
    audio = render_timeline(resolve(load_session_dict(adapted)), seed=SEED)
    edges = ring_edges(audio, period, overlap)
    peak = max(float(np.max(np.abs(edges))), max(
        float(np.max(np.abs(audio[i:min(i+CHUNK, period)])))
        for i in range(overlap, period, CHUNK)))
    if not np.isfinite(peak) or peak <= 1e-6:
        raise ValueError("Invalid rendered peak")
    gain = .5 / peak
    try:
        with sf.SoundFile(tmp, "w", RATE, 2, format="FLAC", subtype="PCM_24") as writer:
            writer.write(edges * gain)
            for i in range(overlap, period, CHUNK):
                writer.write(audio[i:min(i+CHUNK, period)] * gain)
        checked = stats(tmp, period, overlap)
        info = {
            "focus": focus, "file": output.name, "seconds": seconds,
            "sample_rate": RATE, "channels": 2, "frames": period,
            "bytes": tmp.stat().st_size, "sha256": digest(tmp),
            "engine_commit": FARFIELD_COMMIT,
            "preset": original.name, "preset_sha256": digest(original),
            "hold_segment_index": index, "seed": SEED, "overlap_seconds": crossfade,
            "quality": checked,
        }
        tmp.replace(output)
        receipt.write_text(json.dumps(info, indent=2, sort_keys=True) + "\n")
        print(json.dumps(info), flush=True)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--focus", type=int, choices=SOURCES, required=True)
    parser.add_argument("--presets", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    render(args.focus, args.presets, args.output, 32 if args.smoke else PERIOD,
           4 if args.smoke else OVERLAP)


if __name__ == "__main__":
    main()
