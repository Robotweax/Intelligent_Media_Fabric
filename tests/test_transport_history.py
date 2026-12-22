from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from rimf_lab.contracts import ContractError
from rimf_lab.g1_direct_srt import HISTORICAL_G1_BUNDLES
from rimf_lab.g4_faulted_diamond import HISTORICAL_G4_FAULTED_DIAMOND_BUNDLES
from rimf_lab.g4_srt_over_fips import HISTORICAL_G4_BUNDLES
from rimf_lab.g5_srt_group import (
    HISTORICAL_G5_BUNDLES,
    validate_g5_srt_group_bundle,
    validate_g5_srt_group_result,
)
from rimf_lab.g5_srt_group_fips import (
    HISTORICAL_G5_FIPS_BUNDLES,
    validate_g5_srt_group_fips_bundle,
    validate_g5_srt_group_fips_result,
)
from rimf_lab.transport_pins import ACTIVE_PINS


RETAINED = Path(__file__).resolve().parents[1] / "qualification/retained-bundles"
HISTORY = {
    "g1-direct-srt-baseline": HISTORICAL_G1_BUNDLES,
    "g4-srt-over-fips-live": HISTORICAL_G4_BUNDLES,
    "g4-faulted-diamond": HISTORICAL_G4_FAULTED_DIAMOND_BUNDLES,
    "g5-srt-group": HISTORICAL_G5_BUNDLES,
    "g5-srt-group-fips": HISTORICAL_G5_FIPS_BUNDLES,
}


class TransportHistoryTests(unittest.TestCase):
    def test_live_recording_identity_binds_both_revisions_and_build(self):
        header = {
            "configuredProvider": "robotweax-srt",
            "providerVersion": "1.0.1",
            "providerRevision": ACTIVE_PINS.srt_commit,
            "buildProfile": "ubuntu-24.04-release-shared-openssl-pqc-off",
        }
        context = {"telemetry_revision": ACTIVE_PINS.telemetry_commit}
        self.assertTrue(ACTIVE_PINS.matches_recording(header, context))
        for field in header:
            with self.subTest(field=field):
                self.assertFalse(ACTIVE_PINS.matches_recording({**header, field: "other"}, context))
        self.assertFalse(ACTIVE_PINS.matches_recording(header, {}))
        self.assertFalse(ACTIVE_PINS.matches_recording(header, {"telemetry_revision": "0" * 40}))

    def test_every_historical_manifest_has_exactly_one_registration(self):
        found = {family: [] for family in HISTORY}
        for path in RETAINED.glob("*/result.json"):
            raw = path.read_bytes()
            result = json.loads(raw)
            provenance = result["provenance"]
            if (provenance["srt_commit"], provenance["telemetry_commit"]) != (
                ACTIVE_PINS.srt_commit, ACTIVE_PINS.telemetry_commit
            ):
                found[result["evidence_type"]].append(hashlib.sha256(raw).hexdigest())
        for family, registry in HISTORY.items():
            with self.subTest(family=family):
                self.assertCountEqual(found[family], registry.keys())

    def test_group_replay_requires_original_manifest_members_and_provider(self):
        bundles = sorted(RETAINED.glob("2026-11-14-g5-*"))
        self.assertEqual(len(bundles), 4)
        for bundle in bundles:
            if "group-fips" in bundle.name:
                validate = validate_g5_srt_group_fips_bundle
                validate_result = validate_g5_srt_group_fips_result
            else:
                validate = validate_g5_srt_group_bundle
                validate_result = validate_g5_srt_group_result
            with self.subTest(bundle=bundle.name), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "copy"
                shutil.copytree(bundle, folder)
                manifest = folder / "result.json"
                raw = manifest.read_bytes()
                result = json.loads(raw)
                with self.assertRaisesRegex(ContractError, "provenance srt_repository"):
                    validate_result(result)
                manifest.write_bytes(raw + b"\n")
                with self.assertRaisesRegex(ContractError, "result digest mismatch"):
                    validate(folder)

                result["provenance"].update(
                    srt_repository=ACTIVE_PINS.srt_repository,
                    srt_commit=ACTIVE_PINS.srt_commit,
                )
                with self.assertRaisesRegex(ContractError, "provenance telemetry_commit"):
                    validate_result(result)
                result["provenance"]["telemetry_commit"] = ACTIVE_PINS.telemetry_commit
                manifest.write_text(json.dumps(result), encoding="utf-8")
                with self.assertRaisesRegex(ContractError, "provider identity"):
                    validate(folder)

                manifest.write_bytes(raw)
                member = folder / "receiver-source.member-1.jsonl"
                member.write_bytes(member.read_bytes() + b"\n")
                with self.assertRaisesRegex(ContractError, "digest/size mismatch"):
                    validate(folder)
