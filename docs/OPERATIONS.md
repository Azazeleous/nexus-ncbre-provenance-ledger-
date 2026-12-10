# Operations and Evidence Runbook

## Modes

| Mode | Network access | Writes | Use |
|---|---|---|---|
| Offline verify | None | Test artifacts | Header, target, receipt, ledger |
| Node observe | Bitcoin Core RPC reads | Optional local receipt | Chain/template observation |
| Bounded search | Local CPU/workers | Checkpoints | Finite nonce interval |
| Candidate verify | Local verifier | Candidate receipt | Recompute digest and target |
| Submit | Bitcoin Core RPC | Network submission | Only after full block assembly and explicit gate |
| Public publish | GitHub Pages artifact | Sanitized status | Public documentation/metrics |

## Operator sequence

1. Install the package and run tests.
2. Verify the local receipt chain.
3. Configure trusted Bitcoin Core RPC.
4. Query node status; verify mainnet identity and synchronization.
5. Query a live template; record height, previous hash, bits, and template identity.
6. Obtain a consensus-valid 76-byte header prefix from a complete block-assembly layer (external to this baseline).
7. Allocate NCSV stride lanes with non-overlapping lane indices and persist each aligned `next_nonce` checkpoint.
8. Cancel stale work when the parent block changes.
9. Independently recompute any candidate.
10. Resume only from a verified lane checkpoint.
11. Do not submit until complete block assembly and independent block validation exist.
12. Record node response and later chain observation as separate events.
13. Publish only sanitized status fields.

## Telemetry fields

Use event ID/type/schema, UTC timestamp, session/job/worker/correlation IDs, network/height/template identity, header-prefix digest, lane ID/count/range, hashes checked, elapsed time, measured hash rate, candidate nonce/digest/target, verification result, software version, source commit, and previous receipt hash.

Do not record prompts, API keys, RPC credentials, wallet material, personal identifiers, or full private endpoints by default.

## Receipt event taxonomy

`node.connected`, `node.chain_observed`, `template.observed`, `job.admitted`, `lane.allocated`, `lane.checkpointed`, `nonce.range_completed`, `candidate.found`, `candidate.verified`, `block.assembled`, `block.submitted`, `block.node_response`, `block.chain_observed`, `ledger.verified`, `integration.promoted`.

## Incident handling

- RPC timeout/auth failure: stop; do not retry forever.
- Chain/template changed: cancel stale work and record the event.
- Worker heartbeat lost: expire lease and verify checkpoint before reassignment.
- Duplicate/overlapping lane: reject allocation.
- Ledger verification failure: freeze promotion and preserve original evidence.
- Unexpected node response: do not infer acceptance.
- Credential exposure: rotate credentials, revoke sessions, and audit public artifacts.

## Durability

A local hash chain is not an immutable external archive. Back up ledger/checkpoints/config metadata separately, encrypt backups, verify restores, and use independent anchoring for stronger tamper resistance.
