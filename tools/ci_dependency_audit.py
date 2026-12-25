"""Audit installed external pairs AND every universal validation-lock variant.

Only the existing known Torch '+cpu' advisory mapping is applied. This is an
advisory projection, not an installation lock or a binary-integrity assertion.
"""

from __future__ import annotations

import importlib.metadata
import json
import subprocess
import sys
import tempfile
from datetime import UTC, date, datetime
from pathlib import Path

import tomllib
from packaging.utils import canonicalize_name
from packaging.version import Version


def _inventory() -> dict[tuple[str, str], set[str]]:
    root = Path(__file__).resolve().parent.parent
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    private = tomllib.loads((root / "tools/ci/pyproject.toml").read_text(encoding="utf-8"))["project"]
    lock = tomllib.loads((root / "tools/ci/uv.lock").read_text(encoding="utf-8"))
    if (
        type(lock.get("version")) is not int
        or lock["version"] != 1
        or type(lock.get("revision")) is not int
        or lock["revision"] != 5
        or not isinstance(lock.get("package"), list)
    ):
        raise ValueError("Unsupported audit lock schema")
    inventory: dict[tuple[str, str], set[str]] = {}

    def add(name: str, version: str, role: str) -> None:
        if not isinstance(name, str) or not isinstance(version, str):
            raise TypeError("Invalid audit package identity")
        name = canonicalize_name(name, validate=True)
        Version(version)
        inventory.setdefault((name, version), set()).add(role)

    app = canonicalize_name(project["name"], validate=True)
    for dist in importlib.metadata.distributions():
        if canonicalize_name(dist.metadata["Name"], validate=True) != app:
            add(dist.metadata["Name"], dist.version, "installed")
    virtual_count = 0
    registry_count = 0
    for package in lock["package"]:
        if not isinstance(package, dict):
            raise TypeError("Invalid audit package record")
        source = package.get("source")
        if source == {"virtual": "."}:
            if package.get("name") != private["name"] or package.get("version") != private["version"]:
                raise ValueError("Unexpected virtual audit package")
            virtual_count += 1
            continue
        if (
            not isinstance(source, dict)
            or set(source) != {"registry"}
            or source["registry"] not in {"https://pypi.org/simple", "https://download.pytorch.org/whl/cpu"}
        ):
            raise ValueError("Unsupported audit package source")
        add(package.get("name"), package.get("version"), "lock")
        registry_count += 1
    if virtual_count != 1 or not registry_count:
        raise ValueError("Incomplete audit lock inventory")
    return inventory


def _layers(inventory: dict[tuple[str, str], set[str]]) -> list[list[str]]:
    lookups: dict[str, set[str]] = {}
    for name, original in sorted(inventory):
        version = original
        if name == "torch" and version.endswith("+cpu"):
            version = version.removesuffix("+cpu")
            print(f"advisory lookup: torch {original} -> public release {version}")
        lookups.setdefault(name, set()).add(version)
    layers: list[list[str]] = [[] for _ in range(max(map(len, lookups.values())))]
    for name, versions in sorted(lookups.items()):
        for index, version in enumerate(sorted(versions, key=lambda value: (Version(value), value))):
            layers[index].append(f"{name}=={version}")
    expected = {f"{name}=={version}" for name, versions in lookups.items() for version in versions}
    if {pin for layer in layers for pin in layer} != expected or sum(map(len, layers)) != len(expected):
        raise ValueError("Incomplete advisory lookup partition")
    print(
        "advisory inventory: "
        + json.dumps(
            {
                "original_pairs": [
                    {"name": name, "version": version, "roles": sorted(roles)}
                    for (name, version), roles in sorted(inventory.items())
                ],
                "installed_pairs": sum("installed" in roles for roles in inventory.values()),
                "lock_pairs": sum("lock" in roles for roles in inventory.values()),
                "lookup_pairs": len(expected),
                "layers": layers,
            },
            sort_keys=True,
        ),
        flush=True,
    )
    return layers


_PILLOW_PIN = "pillow==13.0.0"
_REVIEW_DEADLINE = date(2027, 2, 1)


def _reviewed_pillow(report: str, today: date, roots: list[Path]) -> bool:
    """Limit the temporary ImageMath decision to the specific unfixed finding."""
    if today >= _REVIEW_DEADLINE:
        return False
    try:
        data = json.loads(report)
        (row,) = data["dependencies"]
        (advisory,) = row["vulns"]
        if not (
            data["fixes"] == []
            and "skip_reason" not in row
            and row["name"] == "pillow"
            and row["version"] == "13.0.0"
            and advisory["id"] == "CVE-2026-137940"
            and advisory["aliases"] == ["GHSA-rr9w-vmjp-9cg9"]
            and advisory["fix_versions"] == []
        ):
            return False
    except (KeyError, TypeError, ValueError):
        return False
    # A new reference in the application or the reviewed dependency sources
    # invalidates the reachability assessment even before the deadline.
    for root in roots:
        if not (root / "__init__.py").is_file():
            return False
        for source in root.rglob("*.py"):
            contents = source.read_bytes().lower()
            if b"imagemath" in contents or b"_imagingmath" in contents:
                return False
    return True


def _pillow_sources() -> list[Path]:
    roots = [Path(__file__).resolve().parents[1] / "quantfit"]
    for package in ("llmcompressor", "transformers", "datasets"):
        roots.append(Path(importlib.metadata.distribution(package).locate_file(package)))
    return roots


def main() -> None:
    layers = _layers(_inventory())
    # Keep every other advisory in the ordinary strict audit. Run the single
    # reviewed package separately so it cannot mask another finding or error.
    for layer in layers:
        if _PILLOW_PIN in layer:
            layer.remove(_PILLOW_PIN)
            layers = [pins for pins in layers if pins] + [[_PILLOW_PIN]]
            break
    failed = False
    with tempfile.TemporaryDirectory(prefix="quantfit-audit-") as name:
        for index, pins in enumerate(layers):
            path = Path(name) / f"advisory-{index + 1}.txt"
            path.write_text("\n".join(pins) + "\n", encoding="utf-8")
            print(f"advisory layer {index + 1}/{len(layers)}: {len(pins)} exact pins", flush=True)
            try:
                is_pillow = pins == [_PILLOW_PIN]
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "pip_audit",
                        "--strict",
                        "--disable-pip",
                        "--no-deps",
                        "--progress-spinner",
                        "off",
                        *(["--format", "json"] if is_pillow else []),
                        "-r",
                        str(path),
                    ],
                    check=False,
                    stdout=subprocess.PIPE if is_pillow else None,
                    encoding="utf-8",
                )
                if is_pillow and result.returncode == 1:
                    print(result.stdout, flush=True)
                    if _reviewed_pillow(result.stdout, datetime.now(UTC).date(), _pillow_sources()):
                        print(
                            "::warning::Pillow 13.0.0 CVE-2026-137940 remains unpatched. "
                            "ImageMath operations are outside the reviewed text workflow. "
                            f"Recheck before {_REVIEW_DEADLINE} or when a fix is listed.",
                            flush=True,
                        )
                        continue
                failed |= result.returncode != 0
            except OSError:
                failed = True
                print("advisory layer unavailable", file=sys.stderr)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
