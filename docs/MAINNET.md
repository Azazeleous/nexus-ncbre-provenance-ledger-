# Bitcoin Mainnet Operations

## Current adapter

The Bitcoin Core adapter supports authenticated JSON-RPC:
- `getblockchaininfo` — network identity, height, best block, difficulty.
- `getblocktemplate` — template metadata and transaction count.
- `submitblock` — full serialized block submission, only when explicitly enabled.

Local primitives provide strict 80-byte header parsing, little-endian nBits/nonce extraction, compact target decoding, SHA-256d, little-endian target comparison, and bounded uint32 nonce search.

## Important implementation boundary

This release does **not** assemble a complete candidate block. Full assembly requires coinbase construction, transaction selection and ordering, merkle-root generation, witness commitment handling, header serialization, and full block serialization. A template response or valid header is not a complete mineable/submittable block.

## Bitcoin Core configuration

Run a fully synchronized Bitcoin Core node. Restrict RPC to a trusted local interface or protected private network. Never expose RPC publicly.

Example configuration fragment:

```ini
server=1
daemon=1
rpcbind=127.0.0.1
rpcallowip=127.0.0.1
rpcuser=REPLACE_WITH_UNIQUE_USER
rpcpassword=REPLACE_WITH_LONG_RANDOM_SECRET
```

Prefer Bitcoin Core's generated rpcauth mechanism or a protected secret provider. Do not commit credentials.

Configure environment variables:

```bash
export BITCOIN_RPC_URL='http://127.0.0.1:8332/'
export BITCOIN_RPC_USER='your-rpc-user'
export BITCOIN_RPC_PASSWORD='your-secret'
export BITCOIN_EXPECTED_CHAIN='main'
```

Then:

```bash
python -m pip install -e .
ncbre node-status
ncbre get-template
```

The chain guard defaults to `main`. A node still synchronizing is not production-ready.

## Header verification and bounded search

`ncbre verify-header <160-hex-character-header>` verifies a serialized header. The Python API `search_nonce_range(prefix76, start, end_exclusive, target)` searches a contiguous half-open interval. The NCSV API `search_nonce_stride(prefix76, start, end_exclusive, lane_index, lane_count, target, next_nonce)` searches the sequence `n0 + i + kL`, reuses the first 64 header bytes as a SHA-256 midstate, and records a lane-aligned `next_nonce` checkpoint. It never wraps uint32 or expands the declared range silently.

Example bounded lane invocation (the 76-byte prefix and target must come from a prepared, independently validated work context):

```bash
ncbre search-stride --prefix76 "$HEADER_PREFIX_76_HEX" --target-hex "$TARGET_HEX" --start 0 --end 4294967296 --lane-index 0 --lane-count 4 --job-id job-001 --arx-checkpoint-hex aabbcc --window-id window-001 --network main --template-id template-001 --next-nonce 0
```

The command records a receipt and checkpoint to the local ledger. Supply a lane-aligned `--next-nonce` to resume. The template observer does not yet construct the coinbase/merkle prefix; the block assembler remains external.

When the parent block changes, work on the old template must be cancelled. Nonce exhaustion requires a new valid template/coinbase/merkle construction, not integer overflow.

## Submission gate

`submitblock` refuses to run unless `NCBRE_ALLOW_SUBMITBLOCK=1` is explicitly set. The caller must supply the complete serialized block as hex. Do not enable this until a complete block assembler and independent block validation exist.

A successful RPC call is not proof of eventual canonical-chain inclusion or reward. Record submitted block hash, RPC response, later node observation, and confirmation separately. No wallet unlock, private-key export, payout signing, or fund movement is implemented.

## Evidence ladder

| Level | Evidence | Claim permitted |
|---|---|---|
| 0 | No RPC | Offline primitives |
| 1 | Authenticated RPC response | Node connectivity |
| 2 | chain=main, synchronized node, live template | Mainnet work observation |
| 3 | Header search + independent PoW check | Candidate header proof-of-work |
| 4 | Complete block passes local consensus checks | Valid block candidate |
| 5 | Node accepts submitblock | Submission accepted by that node |
| 6 | Block observed in active chain | Network inclusion |
| 7 | Coinbase maturity + wallet/account evidence | Reward accounting |

No level may be inferred from a lower one. This code is not a competitive ASIC miner; CPU hash-rate measurements do not establish profitability.
