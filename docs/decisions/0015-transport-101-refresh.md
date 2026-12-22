# ADR-0015 — Transport 1.0.1 and sender fault advice

Proposed on 2026-12-22 and implemented on the migration branch. This updates
the dependency selections in ADR-0010 and ADR-0013 for new experiments.
All qualification decisions and experiment budgets stay unchanged.

## Dependencies for new captures

| Component | Revision | Scope |
| --- | --- | --- |
| [Robotweax Transport v1.0.1](https://github.com/Robotweax/transport/releases/tag/v1.0.1) | `87144bd010f2f678ea4d9b5254e816c0e9e7f133` | Installed public C API and shared ABI 1 |
| [SRT Telemetry](https://github.com/Robotweax/srt_telemetry/commit/181fccf1cb90918c52f046e9271c039312a7301d) | `181fccf1cb90918c52f046e9271c039312a7301d` | Incident peer, public adapter and sender health engine |
| FIPS v0.5.3 | `f4a5b4a8e61e340e6be7551608109a5c399f8353` | Unchanged overlay control |

Rebuild the peer for the ABI change from 0.3 to 1. The five live SRT jobs
[install Transport](../../.github/scripts/build-transport-peer.sh) in a private
build prefix and verify the package version and the peer's resolved
`librobotweax-srt.so.1` before testing. Use Release with OpenSSL and PQC
explicitly disabled to keep the crypto profile fixed. The profile string in new
recordings includes `pqc-off`. Preserve the `robotweax-srt` provider identifier,
`1alpha1` recordings and the existing observation and incident-peer protocols.
The provider version is the Transport release version 1.0.1. The upstream
SRT compatibility version remains 1.5.7.

## Why the Telemetry pin changes

The fault lab reproduced two intermittent sender mistakes on the former
`d03ca452` peer. In `maxbw_too_low` the short-window send rate dipped below
90% of a known 2.8 Mbit/s cap while the queue kept growing. In `outage_6s` a
later RTT peak could suggest changing latency for drops from an already
drained queue. Both failures affected advice even when severity was correct.

The two commits on top of `d03ca452` isolate the fix from unrelated SDK
changes. A measured cap can explain a short pacing dip only within the count
window and with continuing traffic, queue growth and no conflicting loss or
congestion signal. Latency advice from the backlog indicator requires a live
queue or recent sender drops. A separate congestion signal can still recommend
lower bitrate when a path cap follows an outage. The lab checks the actual
socket setting on application and reset. Single scenarios enforce the same
advice checks as the full suite. No fault expectations or thresholds changed.

## Evidence boundary

The [manifest](../../dependency-pins/baselines.json) selects candidates for
new runs. The 34 previously registered manifests and the 14 latest captures
at v0.3.2 and `d03ca452` are all historical. Their original bytes, repository
URLs, versions, binary hashes, timing and conclusions stay intact. The
[replay selector](../../src/rimf_lab/transport_pins.py) looks up the SHA-256
of the original result bytes in the experiment's own registry. Only an exact
match selects the former repository and pins. File hashes, recording identity,
Telemetry context, adapter replay and experiment-specific checks still apply,
including both members of each G5 group. Keep new captures in new directories.

## Required live reruns

Use one Fabric revision and the pinned dependencies above. Retain all outcomes,
including failures. These 14 captures are outstanding.

| Job | Captures | Comparison |
| --- | ---: | --- |
| G1 direct SRT | 1 | Three repetitions of 240 messages of 1024 bytes at 5 ms pacing |
| G4 healthy SRT over FIPS | 1 | Same transfer and sampling contract as the direct control |
| G4 faulted diamond | 8 | Both FIPS timer profiles for each of extended idle, default idle, default with coordinator restart and extended with silent blackhole |
| G5 routed IPv6 | 2 | Broadcast and Backup with one transit blackholed |
| G5 over two FIPS overlays | 2 | Same two modes, one member per overlay |

For the faulted media runs keep the 160 s, 1 Mbit/s MPEG-TS fixture, 1128-byte
datagrams and independent downstream datagram and decoded-frame checks.
Report the measured interruption against [ADR-0012](0012-interruption-budget.md)
and retain the distinction between group continuity and FIPS reconvergence
in [ADR-0014](0014-continuity-by-srt-group.md). Local loopback checks provide
integration coverage only. No gate advances with this selection.
