# Architecture Decision Records

ADRs use four states: `proposed`, `accepted`, `superseded`, and `rejected`. An accepted ADR records
the current engineering decision, not a public product promise.

| ADR | Status | Decision |
| --- | --- | --- |
| [0001](0001-evidence-first-project-scope.md) | accepted | Begin with contracts and retained evidence |
| [0002](0002-external-pinned-dependencies.md) | accepted | Integrate external pinned dependencies first |
| [0003](0003-fips-phase1-baseline.md) | superseded | Historical FIPS v0.4.2 baseline; evidence remains revision-bound |
| [0004](0004-srt-telemetry-adapter-boundary.md) | accepted | Keep SRT semantics in SRT Telemetry and add only explicit Fabric context |
| [0005](0005-srt-fips-requalification.md) | superseded | Historical SRT main and FIPS v0.5.1 refresh |
| [0006](0006-srt-026-baseline.md) | superseded | Historical SRT v0.2.6 selection; its evidence policy is retained |
| [0007](0007-dependency-refresh-2026-10-22.md) | superseded | Historical SRT v0.3.0 and Telemetry `24475483` selection; FIPS v0.5.3, Actions pins and evidence policy retained |
| [0008](0008-srt-031-refresh.md) | superseded | Historical SRT v0.3.1 and Telemetry `1a018dfd` selection |
| [0009](0009-faulted-diamond-media-observation.md) | accepted | Incident-peer media relay, epoch transitions in adapter context, faulted-diamond profile; its Telemetry `1b12f8d7` pin is historical |
| [0010](0010-srt-032-refresh.md) | accepted | SRT v0.3.2; faulted-diamond bundles at the old pins digest-locked; its Telemetry `7a6b8eff` pin is historical |
| [0011](0011-mit-license-and-public-repository.md) | accepted | MIT license; repository made public |
| [0012](0012-interruption-budget.md) | accepted | Interruption budget for one transit failure: hitless target, 6 s single-path floor |
| [0013](0013-telemetry-group-mode-pin.md) | accepted | SRT Telemetry `d03ca452` (incident-peer group mode and its test fix); bundles at `7a6b8eff` digest-locked |
| [0014](0014-continuity-by-srt-group.md) | accepted | Continuity across a path loss comes from an SRT group; FIPS reconvergence is recovery (closes OD-15) |
| [0015](0015-transport-101-refresh.md) | proposed | Transport v1.0.1 and Telemetry `181fccf1` for requalification, with digest-locked replay of all earlier captures |

The next required ADRs cover the pilot workflow and budget, Robotweax SRT crypto profile,
conservative MTU/payload profile, device credentials, contribution signing, CODEOWNERS, and the
product and OEM model.
