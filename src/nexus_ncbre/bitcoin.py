"""Bitcoin proof-of-work primitives and a narrow Bitcoin Core JSON-RPC adapter.

This module verifies headers and searches bounded nonce ranges. It does not assemble
coinbase transactions, witness commitments, merkle roots, or complete block payloads.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

UINT32_MAX = 0xFFFFFFFF
HEADER_SIZE = 80


class BitcoinError(RuntimeError):
    """Malformed Bitcoin data, unsafe operation, or RPC failure."""


def sha256d(data: bytes) -> bytes:
    """Return the raw 32-byte double-SHA-256 digest."""
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def compact_to_target(bits: int | str) -> int:
    """Decode Bitcoin compact nBits into a positive 256-bit target."""
    value = int(bits, 16) if isinstance(bits, str) else bits
    if not 0 <= value <= UINT32_MAX:
        raise BitcoinError("nBits must be uint32")
    exponent, mantissa = value >> 24, value & 0x007FFFFF
    if value & 0x00800000 or mantissa == 0:
        raise BitcoinError("negative or zero compact target")
    target = mantissa >> (8 * (3 - exponent)) if exponent <= 3 else mantissa << (8 * (exponent - 3))
    if not 0 < target < 1 << 256:
        raise BitcoinError("compact target outside 256-bit range")
    return target


def target_to_compact(target: int) -> int:
    """Encode a positive target as compact nBits."""
    if not 0 < target < 1 << 256:
        raise BitcoinError("target outside 256-bit range")
    size = (target.bit_length() + 7) // 8
    compact = target << (8 * (3 - size)) if size <= 3 else target >> (8 * (size - 3))
    if compact & 0x00800000:
        compact >>= 8
        size += 1
    return (size << 24) | (compact & 0x007FFFFF)


@dataclass(frozen=True)
class Header:
    raw: bytes

    def __post_init__(self) -> None:
        if len(self.raw) != HEADER_SIZE:
            raise BitcoinError("Bitcoin header must be exactly 80 bytes")

    @property
    def nonce(self) -> int:
        return int.from_bytes(self.raw[76:80], "little")

    @property
    def bits(self) -> int:
        return int.from_bytes(self.raw[72:76], "little")

    @property
    def digest(self) -> bytes:
        return sha256d(self.raw)

    @property
    def displayed_hash(self) -> str:
        return self.digest[::-1].hex()

    @property
    def pow_integer(self) -> int:
        return int.from_bytes(self.digest, "little")

    def verify_pow(self, target: int | None = None) -> bool:
        bound = compact_to_target(self.bits) if target is None else target
        if not 0 < bound < 1 << 256:
            raise BitcoinError("target outside 256-bit range")
        return self.pow_integer <= bound

    def with_nonce(self, nonce: int) -> Header:
        if not 0 <= nonce <= UINT32_MAX:
            raise BitcoinError("nonce must be uint32")
        return Header(self.raw[:76] + nonce.to_bytes(4, "little"))


@dataclass(frozen=True)
class SearchResult:
    nonce: int | None
    hashes_checked: int
    digest_display: str | None
    target: int
    start_nonce: int
    end_nonce_exclusive: int


def search_nonce_range(prefix76: bytes, start: int, end_exclusive: int, target: int) -> SearchResult:
    """Search the half-open nonce interval [start, end_exclusive)."""
    if len(prefix76) != 76:
        raise BitcoinError("nonce search requires exactly 76 header-prefix bytes")
    if not (0 <= start <= end_exclusive <= 1 << 32):
        raise BitcoinError("nonce interval must remain inside uint32 space")
    if not 0 < target < 1 << 256:
        raise BitcoinError("target outside 256-bit range")
    checked = 0
    for nonce in range(start, end_exclusive):
        digest = sha256d(prefix76 + nonce.to_bytes(4, "little"))
        checked += 1
        if int.from_bytes(digest, "little") <= target:
            return SearchResult(nonce, checked, digest[::-1].hex(), target, start, end_exclusive)
    return SearchResult(None, checked, None, target, start, end_exclusive)


class BitcoinCoreRPC:
    """Minimal authenticated JSON-RPC client; intentionally has no wallet methods."""

    def __init__(self, url: str, username: str, password: str, timeout: float = 10.0):
        if not url.startswith(("http://", "https://")):
            raise BitcoinError("RPC URL must use HTTP or HTTPS")
        if not username or not password:
            raise BitcoinError("RPC username and password are required")
        self.url, self.username, self.password, self.timeout = url, username, password, timeout
        self._request_id = 0

    @classmethod
    def from_env(cls) -> BitcoinCoreRPC:
        return cls(
            os.environ.get("BITCOIN_RPC_URL", "http://127.0.0.1:8332/"),
            os.environ.get("BITCOIN_RPC_USER", ""),
            os.environ.get("BITCOIN_RPC_PASSWORD", ""),
            float(os.environ.get("BITCOIN_RPC_TIMEOUT", "10")),
        )

    def call(self, method: str, params: list[Any] | None = None) -> Any:
        self._request_id += 1
        body = json.dumps({"jsonrpc": "2.0", "id": self._request_id,
                           "method": method, "params": params or []}).encode()
        token = base64.b64encode(f"{self.username}:{self.password}".encode()).decode()
        request = urllib.request.Request(
            self.url, data=body,
            headers={"Authorization": f"Basic {token}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode())
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise BitcoinError(f"Bitcoin Core RPC request failed: {exc}") from exc
        if payload.get("error"):
            raise BitcoinError(f"Bitcoin Core RPC error: {payload['error']}")
        return payload.get("result")

    def chain_info(self) -> dict[str, Any]:
        return self.call("getblockchaininfo")

    def get_block_template(self) -> dict[str, Any]:
        return self.call("getblocktemplate", [{"rules": ["segwit"]}])

    def submit_block(self, block_hex: str) -> Any:
        if os.environ.get("NCBRE_ALLOW_SUBMITBLOCK") != "1":
            raise BitcoinError("submitblock disabled; set NCBRE_ALLOW_SUBMITBLOCK=1 explicitly")
        if not block_hex or len(block_hex) % 2:
            raise BitcoinError("block hex must be non-empty and even-length")
        try:
            bytes.fromhex(block_hex)
        except ValueError as exc:
            raise BitcoinError("block payload is not valid hex") from exc
        return self.call("submitblock", [block_hex])


def check_expected_chain(info: dict[str, Any], expected: str = "main") -> None:
    if info.get("chain") != expected:
        raise BitcoinError(f"wrong Bitcoin network: expected {expected!r}, got {info.get('chain')!r}")

@dataclass(frozen=True)
class StrideSearchResult:
    nonce: int | None
    hashes_checked: int
    digest_display: str | None
    target: int
    start_nonce: int
    end_nonce_exclusive: int
    lane_index: int
    lane_count: int
    next_nonce: int


def sha256d_from_prefix_midstate(prefix76: bytes, nonce: int) -> bytes:
    """Compute SHA-256d while reusing the first 64 header bytes as a SHA-256 midstate.

    Bitcoin's 80-byte header keeps bytes 0..63 constant while only the nonce changes.
    hashlib.copy() clones the first-block SHA-256 state; the final 16 header bytes and
    nonce are then added for each candidate. The second SHA-256 is computed normally.
    """
    if len(prefix76) != 76:
        raise BitcoinError("midstate computation requires exactly 76 header-prefix bytes")
    if not 0 <= nonce <= UINT32_MAX:
        raise BitcoinError("nonce must be uint32")
    first_block_state = hashlib.sha256(prefix76[:64])
    first_hash = first_block_state.copy()
    first_hash.update(prefix76[64:76])
    first_hash.update(nonce.to_bytes(4, "little"))
    return hashlib.sha256(first_hash.digest()).digest()


def search_nonce_stride(
    prefix76: bytes,
    start_nonce: int,
    end_nonce_exclusive: int,
    lane_index: int,
    lane_count: int,
    target: int,
    next_nonce: int | None = None,
) -> StrideSearchResult:
    """Search one NCSV stride lane: n = start + lane_index + k * lane_count.

    The lanes partition [start_nonce, end_nonce_exclusive) without overlap.
    next_nonce is a resumable candidate position belonging to this lane.
    """
    if len(prefix76) != 76:
        raise BitcoinError("stride search requires exactly 76 header-prefix bytes")
    if not (0 <= start_nonce <= end_nonce_exclusive <= 1 << 32):
        raise BitcoinError("nonce search interval must remain inside uint32 space")
    if lane_count <= 0 or not 0 <= lane_index < lane_count:
        raise BitcoinError("lane index must be within a positive lane count")
    if not 0 < target < 1 << 256:
        raise BitcoinError("target outside 256-bit range")

    first = start_nonce + lane_index
    cursor = first if next_nonce is None else next_nonce
    if cursor < first or (cursor - first) % lane_count:
        raise BitcoinError("checkpoint nonce is not aligned to this lane")
    if cursor > end_nonce_exclusive + lane_count - 1:
        raise BitcoinError("checkpoint nonce lies beyond this lane's exhaustion boundary")

    midstate = hashlib.sha256(prefix76[:64])
    checked = 0
    while cursor < end_nonce_exclusive:
        first_hash = midstate.copy()
        first_hash.update(prefix76[64:76])
        first_hash.update(cursor.to_bytes(4, "little"))
        digest = hashlib.sha256(first_hash.digest()).digest()
        checked += 1
        if int.from_bytes(digest, "little") <= target:
            return StrideSearchResult(
                cursor, checked, digest[::-1].hex(), target, start_nonce,
                end_nonce_exclusive, lane_index, lane_count, cursor + lane_count,
            )
        cursor += lane_count

    return StrideSearchResult(
        None, checked, None, target, start_nonce, end_nonce_exclusive,
        lane_index, lane_count, cursor,
    )
