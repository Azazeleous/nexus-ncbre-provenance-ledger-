# Release Evidence Ledger

## Initial baseline — 0.1.0

### Implemented in source baseline
- SHA-256d and strict 80-byte header primitives.
- Compact target conversion, bounded nonce search, and NCSV stride lanes with first-block SHA-256 midstate reuse.
- Bitcoin Core RPC adapter for chain status, template metadata, and explicitly gated raw block submission.
- Model parameter profile arithmetic and digest.
- Optional xAI native SDK client with local SQLite session history.
- Optional xAI native SDK client with local SQLite session history.
- Canonical receipt and hash-linked JSONL ledger.
- NCSV stride lane coordinator, resumable lane checkpoint, ARX/NCSV metadata, and independent candidate verification.
- CLI for node status, template observation, header verification, NCSV stride execution, gated complete-block submission, and ledger verification.
- Static Pages site and sanitized status artifact.
- CI and Pages workflows.

### Explicitly not complete
- Complete Bitcoin block assembly.
- Stratum pool client / ASIC driver.
- Production multi-device lease coordinator and remote checkpoint replication.
- Remote immutable anchoring and production key custody.
- Runtime imports of CRYPTIC, ADAM, Sentinel, OMNI-KERNEL, or Golden Atlas.

### Evidence required before stronger claims
| Evidence | Required record |
|---|---|
| CI | Workflow URL, commit SHA, result, timestamp |
| Mainnet observation | Sanitized chain/height/template identity and timestamp |
| Header verification | Digest, target, verifier version, result |
| Nonce search | Exact interval, hashes checked, elapsed time, outcome |
| Block submission | Block hash, node response, later chain observation |
| Pages | Deployment URL, deployment ID, commit SHA |
| Upstream integration | Pinned source commit, adapter version, test result, reviewer |

Do not claim a gate passed without attaching its evidence.
