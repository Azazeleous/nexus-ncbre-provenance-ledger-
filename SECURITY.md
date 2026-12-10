# Security Policy

## Protected assets

Bitcoin Core RPC credentials, wallet/private-key material, provider API keys, device identity keys, private endpoints, unpublished job metadata, checkpoints, and receipt-chain integrity.

## Boundaries

- RPC defaults to localhost; never expose it publicly.
- No wallet RPC, private-key export, seed phrase handling, or automatic fund movement is implemented.
- Submission is disabled unless `NCBRE_ALLOW_SUBMITBLOCK=1`.
- Public Pages never call private RPC endpoints or contain credentials.
- Local hash chains are tamper-evident, not inherently immutable against privileged host administrators.
- Integrations must be pinned, inspected, scoped, tested, and authorized.
- Imported/generated content is data until reviewed; do not execute automatically.

## Threats and mitigations

| Threat | Mitigation |
|---|---|
| RPC credential disclosure | Local/private RPC, secret provider, redacted logs |
| Wrong network | Expected-chain guard |
| Malformed header/target | Strict length, range and target validation |
| Overlapping nonce work | Coordinator-issued leases and interval checks |
| False mining-success claim | Independent recomputation and evidence ladder |
| Ledger tampering | Hash links, verification, independent backup/anchor |
| Malicious upstream integration | Pin commit, inspect license, sandbox, review |
| Public dashboard leak | Allowlisted sanitized status schema |
| Unintended submission | Explicit operator gate and complete-block requirement |

## Reporting

Do not publish credentials, private endpoints, wallet material, or exploitable vulnerabilities in public issues. Use GitHub private vulnerability reporting if enabled, or contact the repository owner through an established private channel.

Passing unit tests does not prove production security. Stronger claims require independent trust roots, external anchoring, access controls, restore tests, and operational review.
