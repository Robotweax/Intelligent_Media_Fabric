"""Select the exact provider contract for new runs and retained bundle replay."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .contracts import ContractError
from .fips_g2_linux import EXPECTED_FIPS_COMMIT


SRT_REPOSITORY = "https://github.com/Robotweax/transport.git"
EXPECTED_SRT_COMMIT = "87144bd010f2f678ea4d9b5254e816c0e9e7f133"
EXPECTED_SRT_VERSION = "1.0.1"
EXPECTED_TELEMETRY_COMMIT = "181fccf1cb90918c52f046e9271c039312a7301d"


@dataclass(frozen=True)
class TransportPins:
    srt_repository: str
    srt_commit: str
    srt_version: str
    telemetry_commit: str
    build_profile: str
    fips_commit: str | None = None

    def matches_recording(self, header: dict[str, Any], context: Any) -> bool:
        return (
            header.get("configuredProvider") == "robotweax-srt"
            and header.get("providerVersion") == self.srt_version
            and header.get("providerRevision") == self.srt_commit
            and header.get("buildProfile") == self.build_profile
            and isinstance(context, dict)
            and context.get("telemetry_revision") == self.telemetry_commit
        )


ACTIVE_PINS = TransportPins(
    srt_repository=SRT_REPOSITORY,
    srt_commit=EXPECTED_SRT_COMMIT,
    srt_version=EXPECTED_SRT_VERSION,
    telemetry_commit=EXPECTED_TELEMETRY_COMMIT,
    build_profile="ubuntu-24.04-release-shared-openssl-pqc-off",
    fips_commit=EXPECTED_FIPS_COMMIT,
)

# Last pre-ABI-1 captures, before ADR-0015. These values never follow active pins.
PINS_2026_11_13 = {
    "srt_commit": "e45d0edd346e5c427d85e4c3b1ac605c81a23397",
    "srt_version": "0.3.2",
    "telemetry_commit": "d03ca4527b005be0cfbe542ddaac6c0ede5e7955",
}
FIPS_PINS_2026_11_13 = {
    **PINS_2026_11_13,
    "fips_commit": "f4a5b4a8e61e340e6be7551608109a5c399f8353",
}


def read_bundle_result(
    directory: Path, history: dict[str, dict[str, str]], label: str
) -> tuple[dict[str, Any], TransportPins]:
    """Only an exact manifest in this experiment's registry can select old pins."""
    path = directory / "result.json"
    try:
        raw = path.read_bytes()
        result = json.loads(raw.decode("utf-8"))
    except (OSError, ValueError) as exc:
        raise ContractError(f"cannot load JSON {path}: {exc}") from exc
    if not isinstance(result, dict):
        raise ContractError(f"{label} result must be an object")
    historical = history.get(hashlib.sha256(raw).hexdigest())
    if historical is not None:
        return result, TransportPins(
            srt_repository="https://github.com/Robotweax/srt.git",
            build_profile="ubuntu-24.04-release-shared-openssl",
            **historical,
        )
    provenance = result.get("provenance")
    if (
        isinstance(provenance, dict)
        and provenance.get("srt_commit") != ACTIVE_PINS.srt_commit
        and any(provenance.get("srt_commit") == old["srt_commit"] for old in history.values())
    ):
        raise ContractError(f"historical {label} result digest mismatch")
    return result, ACTIVE_PINS
