<div align="center">

# ◈ NEXUS · NCBRE
### Unified Mining & Model Provenance Ledger

**Bitcoin work observation · SHA-256d verification · bounded nonce lanes · cryptographic receipts · model lineage**

[![CI](https://github.com/Azazeleous/nexus-ncbre-provenance-ledger-/actions/workflows/ci.yml/badge.svg)](https://github.com/Azazeleous/nexus-ncbre-provenance-ledger-/actions/workflows/ci.yml)
[![Pages](https://github.com/Azazeleous/nexus-ncbre-provenance-ledger-/actions/workflows/pages.yml/badge.svg)](https://github.com/Azazeleous/nexus-ncbre-provenance-ledger-/actions/workflows/pages.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![Network](https://img.shields.io/badge/Bitcoin-Core%20RPC-mainnet-F7931A)
![Security](https://img.shields.io/badge/defaults-fail--closed-2EA043)

[Public system pages](https://azazeleous.github.io/nexus-ncbre-provenance-ledger-/) · [Architecture](docs/ARCHITECTURE.md) · [Mainnet operations](docs/MAINNET.md) · [Capabilities](docs/CAPABILITIES.md) · [Integrations](docs/INTEGRATIONS.md)

**ONE HISTORY · MANY TRACEABLE BRANCHES · EVERY CLAIM CARRIES EVIDENCE**

</div>

---

## Mission

NEXUS NCBRE joins two related—but deliberately separate—workflows:

1. **Bitcoin proof-of-work handling:** connect to an operator-controlled Bitcoin Core node, inspect chain state and block templates, parse and verify 80-byte headers, search bounded uint32 nonce intervals, independently compare SHA-256d against a target, and submit a complete block only through an explicit operator gate.
2. **Model and execution provenance:** account for model architecture capacity, preserve job/checkpoint metadata, create canonical cryptographic receipts, and connect events in a tamper-evident append-only ledger.

The model profile is provenance metadata. It is **not** a Bitcoin consensus input, does not alter a block header, and does not prove that a model is mining.

## System flow

```text
 BITCOIN CORE RPC ──► LIVE WORK SNAPSHOT ──┐
       │                                   │
       ▼                                   ▼
 chain / template                    MODEL + JOB CONTEXT
       │                              profile / checkpoint
       └────────────────┬──────────────────┘
                        ▼
               NCSV NONCE-LANE ENGINE
              bounded · resumable · cancellable
                        │
                        ▼
                    SHA-256d
                        │
                 TARGET COMPARISON
                  ┌─────┴─────┐
                  ▼           ▼
               NO HIT     CANDIDATE
                  │           │
                  ▼           ▼
              CHECKPOINT   INDEPENDENT VERIFY
                              │
                              ▼
                       BLOCK ASSEMBLY
                       (separate boundary)
                              │
                       explicit submit gate
                              ▼
                        BITCOIN CORE
                              │
                              ▼
                    NODE / CHAIN OBSERVATION
                              │
                              ▼
                 HASH-LINKED PROVENANCE LEDGER
                              │
                              ▼
                  SANITIZED PUBLIC STATUS
```

## Capability truth table

| Capability | State | Evidence required |
|---|---|---|
| SHA-256d and 80-byte header verification | Core primitive | Known vectors and deterministic tests |
| Compact nBits target decoding | Core primitive | Boundary and known-vector tests |
| Bounded uint32 nonce search | Core primitive | Exact interval accounting |
| NCSV stride lanes and resumable checkpoints | Implemented local engine | Disjoint lane coverage, midstate equivalence, checkpoint and receipt tests |
| Bitcoin Core JSON-RPC | Implemented adapter | Authenticated live RPC response |
| Mainnet work observation | Operator-configured | `chain=main`, height, previous hash, bits |
| Complete coinbase / merkle / witness block assembly | Not implemented in this baseline | Full block assembler + independent validation |
| Raw block submission | Explicitly gated adapter | `submitblock` response + follow-up chain observation |
| Model profile accounting | Core primitive | Arithmetic and digest tests |
| Hash-linked local receipt ledger | Core primitive | Full-chain verification and tamper tests |
| Cross-repository runtime integration | Contract-first | Pinned upstream SHA + adapter conformance tests |
| Production mining / rewards | Not claimed | Complete block, node acceptance, chain inclusion, reward evidence |

**Mainnet is not a demo flag.** A successful RPC call proves connectivity, not mining performance, block validity, network acceptance, or a reward.

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
# Optional xAI/Grok adapter: python -m pip install -e ".[xai]"
python -m unittest discover -s tests -v
```

Copy `.env.example` to `.env` and configure a trusted local Bitcoin Core RPC endpoint. The library reads explicit environment variables; it does not publish secrets. See [Mainnet Operations](docs/MAINNET.md).

## Five admission predicates

Every capability must independently satisfy:

- **Authorization** — actor and requested operation are allowed.
- **Capacity** — CPU, memory, disk, network, and execution budgets are bounded.
- **Verification** — inputs, outputs, signatures, hashes, and claims are checked.
- **Boundary** — execution remains inside its declared network, API, filesystem, and privilege scope.
- **Provenance/privacy** — origin and evidence are retained without leaking secrets.

A missing predicate prevents promotion. Unknown evidence remains unknown; a parent component inherits the strictest unresolved state of its required children.

## Mainnet boundary

The Bitcoin adapter supports authenticated `getblockchaininfo`, `getblocktemplate`, and an explicitly gated `submitblock` call. The core supports strict header parsing, target decoding, SHA-256d, and bounded nonce search.

This release does **not** claim to assemble a complete candidate block. Coinbase construction, transaction selection, merkle-root generation, witness commitment handling, and full block serialization remain a separate implementation gate. A valid header is not a complete block.

## Public documentation

- [xAI chat and SQLite history](docs/CHAT.md)
- [Architecture and event flow](docs/ARCHITECTURE.md)
- [Capability and conditional-trigger register](docs/CAPABILITIES.md)
- [Bitcoin mainnet operations](docs/MAINNET.md)
- [Cross-repository integration map](docs/INTEGRATIONS.md)
- [Operations and evidence runbook](docs/OPERATIONS.md)
- [Security policy](SECURITY.md)

## Ecosystem lineage

This project is designed to interoperate through explicit, versioned contracts with:

- [CRYPTIC](https://github.com/Azazeleous/CRYPTIC) — canonical universal mining coordinator, Riemannian field model, deterministic spatial hash.
- [OMNI-KERNEL](https://github.com/Azazeleous/OMNI-KERNEL-The-Oracle-Singularity) — source catalog and mathematical/mining references.
- [The Golden Atlas Forge](https://github.com/Azazeleous/The-Golden-Atlas-Forge) — discovery, normalization, commitments, approval-gated integration.
- [NEXUS-SENTINEL-LEDGER](https://github.com/machackabook/NEXUS-SENTINEL-LEDGER) — receipt schema and mesh contract lineage.
- [Project-NexusCryptic](https://github.com/machackabook/Project-NexusCryptic) — ADAM admission contract.
- [Gaia-The-Nexus-Generation](https://github.com/machackabook/Gaia-The-Nexus-Generation) — factory scheduling contract.
- [nexus-repo-sync](https://github.com/machackabook/nexus-repo-sync) — fast-forward-only synchronization and SHA-256 object-format-aware archive snapshot contract.

These are verified source-lineage references, not a claim that every upstream service is currently connected. See [INTEGRATIONS.md](docs/INTEGRATIONS.md).

## Public status page

The Pages site is a static documentation and observability projection. It can display a sanitized status artifact published by an operator. It cannot access private RPC endpoints, local devices, wallets, or node credentials from a visitor's browser.

## Security and license

Never commit RPC credentials, API keys, wallet files, private keys, seed phrases, or private endpoints. See [SECURITY.md](SECURITY.md).

No license has been selected yet. Public visibility does not itself grant an open-source license; standard copyright restrictions apply until a license is added.
