import subprocess

from cli_docker_bloat_scan import (
    analyse_history,
    duplicate_paths,
    parse_diff,
    parse_history,
    scan_image,
)
from cli_docker_bloat_scan.cli import build_parser

HISTORY = [
    {"CreatedBy": "/bin/sh -c pip install -r requirements.txt", "Size": 250_000_000},
    {"CreatedBy": "/bin/sh -c apt-get update && apt-get install -y curl", "Size": 120_000_000},
    {"CreatedBy": "/bin/sh -c #(nop) COPY file:abc in /app ", "Size": 1000},
]


def test_parse_and_recommendations():
    assert parse_history(HISTORY)[0].size == 250_000_000
    report = analyse_history("app:latest", HISTORY)
    assert report.total_bytes == 370_001_000
    assert report.largest[0].size == 250_000_000
    assert any("pip --no-cache-dir" in r for r in report.recommendations)
    assert any("apt metadata" in r for r in report.recommendations)


def test_parse_diff_and_duplicates():
    diff = "A /app/file.py\nC /usr/lib/lib.so\nD /tmp/old\nA /app/file.py\n"
    assert parse_diff(diff) == ["/app/file.py", "/usr/lib/lib.so", "/app/file.py"]
    assert duplicate_paths(parse_diff(diff)) == {"/app/file.py": 2}


def test_scan_fake_runner():
    def fake(cmd, **kw):
        out = "\n".join(__import__("json").dumps(x) for x in HISTORY)
        return subprocess.CompletedProcess(cmd, 0, out, "")

    report = scan_image("app:latest", runner=fake)
    assert report.total_bytes > 0


def test_cli_parser():
    args = build_parser().parse_args(["app:latest", "--top", "3"])
    assert args.top == 3
