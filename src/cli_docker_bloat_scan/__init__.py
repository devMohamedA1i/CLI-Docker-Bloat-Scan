"""Docker image layer bloat scanner."""

from .core import (
    BloatReport,
    LayerInfo,
    analyse_history,
    duplicate_paths,
    parse_diff,
    parse_history,
    recommendations_for_layers,
    scan_image,
)

__version__ = "0.1.0"
__all__ = [
    "BloatReport",
    "LayerInfo",
    "analyse_history",
    "duplicate_paths",
    "parse_diff",
    "parse_history",
    "recommendations_for_layers",
    "scan_image",
]
