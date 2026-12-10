# System Architecture

## Two planes, one evidence chain

Bitcoin consensus work and model provenance are separate planes. They meet through a job receipt, not by injecting model metadata into consensus fields.

```text
                  OPERATOR / POLICY
                         |
                ADMITTANCE EVALUATOR
      Authorization · Capacity · Verification · Boundary · Provenance
                         |
             +-----------+-----------+
             v                       v
       BITCOIN WORK PLANE       MODEL CONTEXT PLANE
       Bitcoin Core RPC         Model profile
       chain + template         checkpoint/job identity
             |                       |
             +-----------+-----------+
                         v
                NCSV SEARCH COORDINATOR
                bounded / resumable lanes
                         |
                         v
                   SHA-256d SEARCH
                         |
                  TARGET COMPARISON
                    /         \
                 NO HIT      CANDIDATE
                   |            |
               CHECKPOINT   INDEPENDENT VERIFY
                                |
                         BLOCK ASSEMBLY
                         (separate boundary)
                                |
                         explicit submit gate
                                |
                           BITCOIN CORE
                                |
                         node/chain evidence
                                |
                       HASH-LINKED LEDGER
```

## Five admission predicates

Every capability independently satisfies:
- **A — Authorization:** actor and operation are allowed.
- **C — Capacity:** CPU, memory, disk, network, and execution budgets are bounded.
- **V — Verification:** inputs, outputs, signatures, hashes, and claims are checked.
- **B — Boundary:** execution remains within its declared scope.
- **P — Provenance/privacy:** origin and evidence are retained without leaking secrets.

`ADMIT(x) = A(x) ∧ C(x) ∧ V(x) ∧ B(x) ∧ P(x)`

GREEN requires every required predicate to pass; YELLOW means evidence is missing/unknown; RED means a required check failed. Parents inherit the strictest unresolved child state.

## Bitcoin header contract

Bitcoin's header is exactly 80 serialized bytes:

| Offset | Size | Field |
|---:|---:|---|
| 0 | 4 | version |
| 4 | 32 | previous block hash |
| 36 | 32 | merkle root |
| 68 | 4 | time |
| 72 | 4 | nBits |
| 76 | 4 | nonce |

The nonce and nBits are little-endian. SHA-256d is computed over the serialized header. For proof-of-work comparison, the digest is interpreted as a little-endian integer; the conventional displayed hash reverses digest bytes.

Model profile, checkpoint label, job ID, lane ID, and telemetry are provenance only—not Bitcoin header fields.

## NCSV lanes

For lane index i and lane count L, candidate allocation can use `nonce(i,k) = start + i + kL`. Every lane records the work identity, header-prefix digest, lane index/count, exclusive interval, next nonce, completed hash count, worker identity, software revision, checkpoint sequence, and prior receipt hash.

The coordinator must prove that ranges do not overlap and that their union matches the declared interval. The NCSV engine uses `n(i,k) = n0 + i + kL`; each lane resumes from its own `next_nonce`. The first 64 header bytes remain invariant during nonce-only search, so the engine clones a SHA-256 state after that first block and hashes the changing 16-byte tail plus nonce for each candidate. The second SHA-256 and target comparison still run for every candidate. Striding schedules candidates; it does not predict SHA-256d output or reverse SHA-256.

`NCSVJobMetadata` records the job ID, ARX checkpoint hex, NCSV window ID, network, optional template ID, and optional extranonce context. Extranonce context remains provenance metadata; it is never packed into or confused with Bitcoin's uint32 header nonce. A mining receipt includes the complete 76-byte header prefix and, when found, the full 80-byte candidate header so an independent verifier can reproduce the result.

## Receipt lifecycle

1. Canonicalize event data.
2. Hash the receipt body.
3. Link it to the previous chain hash.
4. Append and fsync the record.
5. Verify the full chain before relying on it.
6. Export a sanitized public projection only.

A local hash chain is tamper-evident, not immutable against a privileged host administrator. External anchoring, independent key custody, and tested backups are separate production gates.

## Device mesh

Workers must be enrolled and uniquely identified, assigned bounded non-overlapping intervals, and given expiring leases. Workers report progress; they do not allocate ranges by guess. A coordinator validates lease identity and interval before accepting progress. Device enrollment, mutual authentication, revocation, and hardware-backed keys require explicit NEXUS security integration.

## Public observability

GitHub Pages is a static public projection. It may render sanitized chain height, last observation, aggregate counters, and receipt verification status from a published JSON file. It must never contain RPC credentials or connect a visitor's browser to a private node.
