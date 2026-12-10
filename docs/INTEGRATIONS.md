# Ecosystem Integration Map

## Strategy

Consume upstream capabilities through narrow, versioned interfaces and evidence receipts. Canonical source remains in its owning repository. This project records contract, source revision, status, and test evidence; it does not silently copy whole repositories or claim a linked project is running.

## Confirmed lineage from inspected repositories

| Upstream | Source / contract | Proposed NCBRE role | Evidence boundary |
|---|---|---|---|
| [CRYPTIC](https://github.com/Azazeleous/CRYPTIC) | `src/mining/universal.py`, `src/geometry/riemannian.py`, `src/geometry/hash_grid.py` | Mining coordination and optional spatial/geometry analysis | Portfolio merge receipt dated 2026-12-03 records PR #54/#55 and successful checked workflows. Pin a commit and add adapter tests before runtime use. |
| [OMNI-KERNEL](https://github.com/Azazeleous/OMNI-KERNEL-The-Oracle-Singularity) | `docs/CRYPTIC_MATHEMATICAL_CORE_V1.md` and catalog | Kernel source catalog and mathematical/mining reference | Catalog/documentation lineage, not a live worker. |
| [Golden Atlas Forge](https://github.com/Azazeleous/The-Golden-Atlas-Forge) | README maps `src/crypto_commitments.py`, `src/repair_mining.py` | Discovery, artifact normalization, commitments, approval-gated repair intake | README establishes component scope; inspect exact source and tests before importing. |
| [NEXUS-SENTINEL-LEDGER](https://github.com/machackabook/NEXUS-SENTINEL-LEDGER) | Receipt schema and mesh contract (portfolio receipt records PR #3 merge `ff605798...`) | Receipt interoperability and remote evidence transport | Contract lineage; no claim that a live Sentinel service is attached. |
| [Project-NexusCryptic](https://github.com/machackabook/Project-NexusCryptic) | ADAM integration contract (PR #11 merge `044fe57f...`) | Admission and promotion interface | Contract only until authorized policy/evidence services are configured. |
| [Gaia-The-Nexus-Generation](https://github.com/machackabook/Gaia-The-Nexus-Generation) | Factory scheduling contract (PR #10 merge `08f0f2b4...`) | Bounded scheduling and orchestration | Scheduling contract does not prove remote worker execution. |\n| [nexus-repo-sync](https://github.com/machackabook/nexus-repo-sync) | `docs/NCBRE_SYNC_CONTRACT_V1.md` | SHA-256 object-format-aware source synchronization | Native Git only when object formats match; otherwise exact-commit archive snapshot, never represented as full history. |

## Sentinel and Continuity operational contracts

The inspected `machackabook/NEXUS-SENTINEL-LEDGER` README describes an append-only claim surface, remedy-card catalog, heartbeat/cascade workflows, verified artifact retrieval, network-probe receipts, and a guarded CURRENT/FALLBACK hot-swap invariant. It explicitly treats ALERT as an observation—not permission to execute arbitrary repair code. NCBRE should consume receipt and health contracts only; it must not import Sentinel remediation shell scripts into the mining process or let a mining receipt trigger device repair.

The inspected `machackabook/Project-NexusCryptic` README documents a one-repository-per-hop waterfall, append-only stamps, no history rewrite, and operator-injected cascade authorization. Its ADAM contract is a useful promotion boundary: NCBRE may create a proposal and evidence packet, but may not automatically rewrite or cascade changes across sibling repositories.

The inspected `machackabook/Gaia-The-Nexus-Generation` README describes a factory loop (intent → plan → compute → build → verify → package → deliver) and an additive bounded discovery-job contract. NCBRE can publish a validated job/result envelope to that scheduler after its own checks. A factory schedule is not proof that a worker ran.

The inspected `machackabook/nexus-repo-sync` README describes fast-forward-only synchronization and explicitly stops on divergence. Any future sync adapter must preserve that invariant: divergence means review, never reset or force-push.

## Other account repositories: candidate-only

The connected Machackabook account inventory also includes `Nexus_Core`, `termux-app`, `termux-packages`, and `adb_trace`. These may support device enrollment or mobile telemetry, but their source interfaces, license, and security posture have not yet been reviewed for this integration. They are not dependencies.

## Integration protocol

1. Inspect exact source files and license.
2. Pin immutable commit SHA or signed release.
3. Define a narrow typed adapter.
4. Record source origin and digest in an integration receipt.
5. Run unit, contract, and security tests here.
6. Keep optional integrations disabled until trust roots and services are configured.
7. Promote only after independent review.

## Object-format compatibility\n\nThe NCBRE repository uses SHA-256 Git object identifiers. A SHA-1-only client may fail before checkout. The sync contract therefore permits an exact-commit archive snapshot as a read-only fallback, with an archive digest and explicit `ARCHIVE_SNAPSHOT` label. It must never be represented as a full clone or a preserved commit graph. See [nexus-repo-sync contract](https://github.com/machackabook/nexus-repo-sync/blob/main/docs/NCBRE_SYNC_CONTRACT_V1.md).\n\n## Preservation rules

- Never force-push or overwrite upstream branches.
- Never delete historical branches or receipts to imply convergence.
- Do not sync secrets, wallet files, private node configuration, or local databases.
- A merged documentation contract is not an active runtime connection.
- Cross-account write changes require repository-specific review; this baseline adds lineage and adapter boundaries only.
