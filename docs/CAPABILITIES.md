# Capability and Conditional-Trigger Register

## Execution states

- **AVAILABLE:** local code exists and can run offline.
- **CONFIGURATION_REQUIRED:** requires an operator-supplied service, endpoint, or credential.
- **GATED:** requires a separate explicit authorization.
- **CONTRACT_ONLY:** integration interface is documented; runtime adapter is absent.
- **NOT_IMPLEMENTED:** no implementation is claimed.
- **EVIDENCE_REQUIRED:** stronger operational claim needs independent evidence.

## Function inventory

| Function | State | Trigger / prerequisite | Failure behavior |
|---|---|---|---|
| SHA-256d | AVAILABLE | Input bytes | Invalid input fails |
| 80-byte header parser | AVAILABLE | Exactly 80 bytes | Rejects other lengths |
| Compact target decoder | AVAILABLE | Positive uint32 nBits | Rejects negative/zero/out-of-range |
| Header PoW verifier | AVAILABLE | Header and target/nBits | Malformed target raises |
| Bounded nonce search | AVAILABLE | 76-byte prefix, bounded interval, target | Rejects invalid range; never wraps |\n| NCSV stride search + midstate reuse | AVAILABLE | Header prefix, target, lane index/count, aligned checkpoint | Rejects misaligned checkpoints and overlapping allocations |
| Bitcoin Core chain status | CONFIGURATION_REQUIRED | URL + RPC username/password | Fails on auth/network/RPC errors |
| Live template read | CONFIGURATION_REQUIRED | Authenticated node and template support | No fabricated work |
| Mainnet guard | CONFIGURATION_REQUIRED | Expected chain defaults to main | Rejects wrong chain |
| Raw block submission | GATED | Complete block hex + NCBRE_ALLOW_SUBMITBLOCK=1 | Refuses if gate unset |
| Model profile | AVAILABLE | Positive dimensions and valid arithmetic | Rejects impossible accounting |
| Canonical receipt | AVAILABLE | JSON-safe payload | Serialization errors surface |
| Local append-only ledger | AVAILABLE | Writable path | Filesystem errors surface |
| Ledger verification | AVAILABLE | Existing JSONL ledger | Stops at first broken link |
| xAI chat + SQLite history | CONFIGURATION_REQUIRED | Install `.[xai]`, set XAI_API_KEY and XAI_MODEL, create ChatStore, call send() | Missing config/dependency fails before network request; provider errors do not fabricate assistant messages |
| Full Bitcoin block assembler | NOT_IMPLEMENTED | Coinbase/merkle/witness/transactions | No complete-block claim |
| ASIC / Stratum client | NOT_IMPLEMENTED | Separate pool adapter and authorization | No pool-mining claim |
| Wallet signing / payout | NOT_IMPLEMENTED | Intentionally excluded | No wallet/key actions |
| Device enrollment and mesh | CONTRACT_ONLY | NEXUS identity, mTLS, grants, revocation | Unenrolled worker denied |
| ADAM promotion | CONTRACT_ONLY | External policy and evidence provider | No automatic promotion |
| Remote immutable anchor | EVIDENCE_REQUIRED | Independent anchor and trust roots | Local ledger remains local |
| Public Pages | AVAILABLE | GitHub Pages deployment | Unknown when status absent |
| Browser-to-private-RPC | NOT_IMPLEMENTED | Prohibited by design | Never expose node |

## Conditional triggers

1. **RPC connection:** only invoked by explicit node-status/template commands or an explicitly constructed RPC client.
2. **Network guard:** expected chain defaults to `main`; mismatched network stops the command.
3. **Submission:** `submitblock` requires `NCBRE_ALLOW_SUBMITBLOCK=1` and caller-provided complete block hex.
4. **Ledger writes:** only occur when a caller explicitly appends an event; importing the package does not create files.
5. **Public status:** only sanitized, allowlisted values are published.
6. **Promotion:** discovery, parsing, or scoring does not imply authorization or promotion.

## No hidden behavior

There are no undocumented kill switches, secret mining pools, hidden wallet calls, credential harvesting, remote shell, or automatic repository mutation. Every new conditional path must be added here and covered by tests before release.

## Status aggregation

GREEN means every required child passed. YELLOW means evidence is incomplete or unknown. RED means a required check failed. Unknown is never silently converted to success.
