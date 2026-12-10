"""Read-only verifier for a single acquired corpus snapshot.

It never downloads, transforms, imports, or moves source data. A failed gate is
reported as QUARANTINED; the caller must keep the artifact outside production.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ALLOWED_RIGHTS = {"approved", "restricted"}
BLOCKED_RIGHTS = {"permission_required", "unknown", "rejected"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _parse_time(value: str) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def verify_snapshot(artifact: Path, manifest_path: Path, registry_path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    manifest = {}
    registry = {}

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"Manifest cannot be read as UTF-8 JSON: {exc}")

    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"Source registry cannot be read as UTF-8 JSON: {exc}")

    if errors:
        return {"status": "QUARANTINED", "errors": errors, "warnings": warnings}

    sources = registry.get("sources", [])
    source = next((s for s in sources if s.get("source_id") == manifest.get("source_id")), None)
    if source is None:
        errors.append("source_id is not present in the source registry")
    else:
        rights = source.get("rights_status")
        if rights in BLOCKED_RIGHTS or rights not in ALLOWED_RIGHTS:
            errors.append(f"source rights_status '{rights}' does not permit acquisition")
        if not source.get("license_url") and not manifest.get("written_permission_reference"):
            errors.append("source has no recorded license URL or written permission reference")
        if not source.get("required_attribution"):
            errors.append("source registry has no required_attribution statement")

    required = ("source_id", "source_url", "source_version", "language",
                "acquired_at", "sha256", "attribution", "terms_evidence",
                "reviewed_by", "rights_decision")
    for field in required:
        if not manifest.get(field):
            errors.append(f"manifest missing required field '{field}'")

    if manifest.get("rights_decision") not in {"approved", "restricted_exact_use"}:
        errors.append("rights_decision must be approved or restricted_exact_use")
    if not _parse_time(manifest.get("acquired_at", "")):
        errors.append("acquired_at must be an ISO-8601 timestamp")
    if not SHA256_RE.fullmatch(str(manifest.get("sha256", ""))):
        errors.append("manifest sha256 must be 64 lowercase hexadecimal characters")

    try:
        raw = artifact.read_bytes()
    except OSError as exc:
        errors.append(f"Artifact cannot be read: {exc}")
        raw = b""

    actual_hash = hashlib.sha256(raw).hexdigest() if raw else ""
    if raw and manifest.get("sha256") != actual_hash:
        errors.append("artifact SHA-256 does not match manifest")
    if raw:
        try:
            decoded = raw.decode("utf-8", errors="strict")
            if not decoded.strip():
                errors.append("artifact is empty or whitespace-only")
            if manifest.get("language") == "ar" and not any("\u0600" <= ch <= "\u06ff" for ch in decoded):
                errors.append("language is ar but no Arabic Unicode characters were found")
        except UnicodeDecodeError as exc:
            errors.append(f"artifact is not valid UTF-8: {exc}")

    if manifest.get("source_id") and source and manifest.get("source_url") != source.get("source_url"):
        warnings.append("manifest source_url differs from registry source_url; confirm this is an approved edition-specific endpoint")
    if manifest.get("transformed") is True:
        errors.append("canonical source artifact must not be transformed; store derived/search text separately")
    if not manifest.get("snapshot_id"):
        warnings.append("snapshot_id is absent; assign an immutable acquisition identifier")

    return {
        "status": "APPROVED_FOR_REVIEW" if not errors else "QUARANTINED",
        "artifact": str(artifact),
        "source_id": manifest.get("source_id"),
        "actual_sha256": actual_hash or None,
        "errors": errors,
        "warnings": warnings,
        "note": "APPROVED_FOR_REVIEW is not expert verification or automatic production approval."
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--registry", default=Path("data/source_registry.json"), type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    report = verify_snapshot(args.artifact, args.manifest, args.registry)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Snapshot status: {report['status']}")
        print(f"SHA-256: {report.get('actual_sha256')}")
        for item in report["errors"]:
            print(f"ERROR: {item}")
        for item in report["warnings"]:
            print(f"WARNING: {item}")
        print(report["note"])
    return 0 if report["status"] == "APPROVED_FOR_REVIEW" else 1


if __name__ == "__main__":
    sys.exit(main())
