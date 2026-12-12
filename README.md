# cli-docker-bloat-scan

Inspect Docker image layers to pinpoint oversized caches, duplicate files, and image-slimming wins.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Images grow through package caches and repeated COPY layers that are invisible in a Dockerfile. This scanner ranks layers by size and calls out common clean-up omissions.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

Docker must be available on `PATH`.

2. Scan an image:

```bash
cli-docker-bloat-scan myapp:latest --top 10
```

3. Emit JSON:

```bash
cli-docker-bloat-scan myapp:latest --json > bloat.json
```

## Architecture

`docker history --format {{json .}}` output is parsed into layers. The report totals bytes, ranks largest layers, and recommends same-layer cleanup for apt/pip/npm caches. Diff parsing helpers surface duplicated paths.

## Usage

```python
from cli_docker_bloat_scan import analyse_history

report = analyse_history("app:latest", history_entries)
print(report.largest[0])
```

CLI flags: positional `image`, `--json`, and `--top N`.

## License

Apache-2.0. See [LICENSE](LICENSE).
