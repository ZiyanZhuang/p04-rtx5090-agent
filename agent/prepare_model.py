"""Verify public assets and prepare the directory layout used by the Agent."""

import argparse
import hashlib
import json
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory


ASSETS = Path(__file__).with_name("model-assets.json")


def verify(path, asset):
    if path.stat().st_size != asset["bytes"]:
        raise ValueError(f"Unexpected size: {path.name}")
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != asset["sha256"]:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    print(f"Verified {path.name}", flush=True)


def in_directory(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes the runtime directory: {name}")
    return path


def check_runtime(root, assets):
    receipt = json.loads((root / "runtime-receipt.json").read_bytes())
    if receipt["tag"] != assets["tag"] or receipt["archives"] != assets["archives"]:
        raise ValueError("Existing runtime does not match this package's release manifest")
    if not in_directory(root, receipt["server"]).is_file():
        raise FileNotFoundError("llama-server is missing")
    if not receipt["libdirs"] or not all(in_directory(root, name).is_dir() for name in receipt["libdirs"]):
        raise FileNotFoundError("A declared runtime library directory is missing")


def install_runtime(root, assets, downloads):
    archives = assets["archives"]
    for kind, asset in archives.items():
        verify(downloads / asset["name"], asset)

    with TemporaryDirectory(prefix="llama-stage-", dir=root.parent) as temporary:
        staging = Path(temporary) / "runtime"
        staging.mkdir()
        for kind, asset in archives.items():
            destination = staging / kind
            destination.mkdir()
            with tarfile.open(downloads / asset["name"], "r:gz") as archive:
                archive.extractall(destination, filter="data")

        servers = sorted(p for p in (staging / "llama").rglob("llama-server") if p.is_file())
        if len(servers) != 1:
            raise ValueError("Expected one llama-server in the verified release")
        libdirs = [servers[0].parent]
        for kind in archives:
            libdirs.extend(sorted({p.parent for p in (staging / kind).rglob("*.so*") if p.is_file()}))
        receipt = {
            "tag": assets["tag"],
            "server": servers[0].relative_to(staging).as_posix(),
            "libdirs": [p.relative_to(staging).as_posix() for p in dict.fromkeys(libdirs)],
            "archives": archives,
        }
        (staging / "runtime-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf8")
        check_runtime(staging, assets)
        if root.exists():
            raise FileExistsError(f"Runtime now exists: {root}")
        staging.rename(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path, help="directory containing the three public GGUF shards")
    parser.add_argument("archives_dir", type=Path, nargs="?", help="directory containing both official runtime archives")
    args = parser.parse_args()
    assets = json.loads(ASSETS.read_bytes())
    model_dir = args.model_dir.resolve(strict=True)
    model = assets["model"]
    receipt = model_dir / "model-receipt.json"
    if receipt.is_file() and json.loads(receipt.read_bytes()) != model:
        parser.error("existing model-receipt.json differs from the pinned model manifest")
    for asset in model["files"]:
        verify(model_dir / asset["name"], asset)

    runtime = assets["runtime"]
    runtime_root = model_dir.parent / runtime["directory"]
    if not runtime_root.exists():
        if args.archives_dir is None:
            parser.error("provide the official archive directory to install llama.cpp")
        install_runtime(runtime_root, runtime, args.archives_dir.resolve(strict=True))
    check_runtime(runtime_root, runtime)
    if not receipt.exists():
        with receipt.open("x", encoding="utf8") as out:
            out.write(json.dumps(model, indent=2) + "\n")
    print(f"Ready. Set the Model field to {model_dir}")


if __name__ == "__main__":
    main()
