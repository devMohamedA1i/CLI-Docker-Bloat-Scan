"""Inspect Docker image history and layers for bloat."""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class LayerInfo:
    created_by: str
    size: int

    def to_dict(self):
        return {"created_by": self.created_by, "size": self.size}


@dataclass(frozen=True, slots=True)
class BloatReport:
    image: str
    total_bytes: int
    layers: tuple[LayerInfo, ...]
    recommendations: tuple[str, ...]

    @property
    def largest(self):
        return sorted(self.layers, key=lambda layer: layer.size, reverse=True)

    def to_dict(self):
        return {
            "image": self.image,
            "total_bytes": self.total_bytes,
            "layers": [layer.to_dict() for layer in self.layers],
            "largest_layers": [layer.to_dict() for layer in self.largest[:5]],
            "recommendations": list(self.recommendations),
        }


def parse_history(payload):
    data = json.loads(payload) if isinstance(payload, str) else payload
    layers = []
    for entry in data or []:
        layers.append(LayerInfo(str(entry.get("CreatedBy", "")), int(entry.get("Size", 0))))
    return layers


def parse_diff(output):
    added = []
    for line in (output or "").splitlines():
        parts = line.split(maxsplit=1)
        if len(parts) == 2 and parts[0] in {"A", "C"}:
            added.append(parts[1])
    return added


def recommendations_for_layers(layers):
    recs = []
    for layer in layers:
        command = layer.created_by.lower()
        if layer.size > 100_000_000:
            recs.append(f"large layer ({layer.size} bytes): {layer.created_by[:80]}")
        if "apt-get install" in command and "rm -rf /var/lib/apt/lists" not in command:
            recs.append("clean apt metadata in the same RUN layer")
        if "pip install" in command and "--no-cache-dir" not in command:
            recs.append("use pip --no-cache-dir to avoid cache layers")
        if "npm install" in command and "npm cache clean" not in command:
            recs.append("clean npm cache in the same RUN layer")
    seen = []
    for rec in recs:
        if rec not in seen:
            seen.append(rec)
    return tuple(seen)


def duplicate_paths(paths):
    counts = Counter(paths)
    return {path: count for path, count in sorted(counts.items()) if count > 1}


def analyse_history(image, payload):
    layers = parse_history(payload)
    return BloatReport(
        image=image,
        total_bytes=sum(layer.size for layer in layers),
        layers=tuple(layers),
        recommendations=recommendations_for_layers(layers),
    )


def scan_image(image, runner=subprocess.run):
    result = runner(
        ["docker", "history", "--format", "{{json .}}", image],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr or "docker history failed")
    entries = []
    for line in (result.stdout or "").splitlines():
        if line.strip():
            entries.append(json.loads(line))
    return analyse_history(image, entries)
