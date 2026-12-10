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

1. Install package and run tests.
2. Verify local receipt chain.
3. Configure trusted Bitcoin Core RPC.
4. Query node status; check mainnet and synchronization.
5. Query template; record height, previous hash, bits, and template identity.
6. Cancel stale work when parent block changes.
7. Allocate non-overlapping bounded intervals.
8. Persist checkpoints and resume only from verified state.
9. Independently recompute candidates.
10. Do not submit until complete block assembly and independent validation exist.
11. Record node response and later chain observation as separate events.
12. Publish only sanitized status fields.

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
