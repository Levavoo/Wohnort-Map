"""Run from an empty build folder after preparing the review snapshot and SPA."""

import hashlib
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "desktop"
runtime = Path("python.zip")
if not runtime.exists():
    with urlopen(
        "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip",
        timeout=120,
    ) as r:
        runtime.write_bytes(r.read())
if not Path("deps").exists():
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--target",
            "deps",
            "--platform",
            "win_amd64",
            "--python-version",
            "3.12",
            "--only-binary=:all:",
            "-r",
            str(HERE / "windows.txt"),
        ],
        check=True,
    )
web = ROOT / "frontend/.output/public"
if 'apiBase:"/api/v1"' not in (web / "index.html").read_text(encoding="utf8"):
    raise RuntimeError("Generate the desktop frontend first")
with zipfile.ZipFile("payload.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=6) as out:
    with zipfile.ZipFile(runtime) as src:
        for name in src.namelist():
            if name != "python312._pth":
                out.writestr(name, src.read(name))
    out.writestr("python312._pth", "python312.zip\n.\nbackend\ndeps\n")
    for folder, dest in [
        (Path("deps"), "deps"),
        (ROOT / "backend/app", "backend/app"),
        (web, "web"),
        (ROOT / "resources/2026-12", "resources/2026-12"),
    ]:
        for f in sorted(folder.rglob("*")):
            if not f.is_file() or "__pycache__" in f.parts or f.suffix == ".pyc":
                continue
            if dest == "backend/app" and f.suffix != ".py":
                continue
            out.write(f, Path(dest) / f.relative_to(folder))
    out.write(ROOT / "backend/.env.example", "backend/.env")
    for name in ("desktop.py", "review.py", "check_preview.py", "README.md"):
        out.write(HERE / name, name)
    out.write("review.db", "review.db")
shutil.copyfile(HERE / "launcher.go", "launcher.go")
subprocess.run(
    [
        "go",
        "build",
        "-trimpath",
        "-ldflags=-s -w",
        "-o",
        "Wohnort-Map.exe",
        "launcher.go",
    ],
    env=dict(os.environ, GOOS="windows", GOARCH="amd64", CGO_ENABLED="0"),
    check=True,
)

# Also produce a repository layout. Keep the standalone executable above intact.
bundle = Path("repository")
parts = bundle / "desktop" / "runtime"
parts.mkdir(parents=True, exist_ok=True)
for old in parts.glob("part-[0-9][0-9]"):
    old.unlink()
data = Path("payload.zip").read_bytes()
size = 3_000_000
if len(data) > size * 100:
    raise ValueError("Runtime exceeds the two-digit part format")
for index, start in enumerate(range(0, len(data), size)):
    (parts / f"part-{index:02}").write_bytes(data[start : start + size])
(parts / ".gitattributes").write_text("part-* binary\n", encoding="ascii")
shutil.copyfile(HERE / "launcher.go", bundle / "launcher.go")
(bundle / "payload.zip").write_bytes(b"")
subprocess.run(
    [
        "go",
        "build",
        "-trimpath",
        "-ldflags=-s -w -X main.runtimeSHA=" + hashlib.sha256(data).hexdigest(),
        "-o",
        "Wohnort-Map.exe",
        "launcher.go",
    ],
    cwd=bundle,
    env=dict(os.environ, GOOS="windows", GOARCH="amd64", CGO_ENABLED="0"),
    check=True,
)
