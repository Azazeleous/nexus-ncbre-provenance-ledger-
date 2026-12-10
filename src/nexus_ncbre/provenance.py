"""Canonical provenance receipts and a tamper-evident local JSONL chain."""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def make_receipt(event_type: str, payload: dict[str, Any], source: str = "nexus-ncbre") -> dict:
    body = {
        "schema": "NEXUS_NCBRE_RECEIPT_V1",
        "event_type": event_type,
        "source": source,
        "timestamp_unix": int(time.time()),
        "payload": payload,
    }
    return {**body, "receipt_sha256": digest(body)}


class AppendOnlyLedger:
    """Append-only hash-linked ledger. External anchoring is a separate production gate."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def last_hash(self) -> str | None:
        if not self.path.exists() or not self.path.stat().st_size:
            return None
        return json.loads(self.path.read_bytes().splitlines()[-1])["chain_sha256"]

    def append(self, event_type: str, payload: dict[str, Any]) -> dict:
        receipt = make_receipt(event_type, payload)
        envelope = {**receipt, "previous_receipt_sha256": self.last_hash()}
        envelope["chain_sha256"] = digest(envelope)
        fd = os.open(self.path, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
        try:
            with os.fdopen(fd, "ab", closefd=False) as stream:
                stream.write(canonical_json(envelope) + b"\n")
                stream.flush()
                os.fsync(stream.fileno())
        finally:
            os.close(fd)
        return envelope

    def verify(self) -> tuple[bool, int, str | None]:
        previous, count = None, 0
        if not self.path.exists():
            return True, 0, None
        for raw in self.path.read_bytes().splitlines():
            row = json.loads(raw)
            supplied = row.pop("chain_sha256")
            if row.get("previous_receipt_sha256") != previous or digest(row) != supplied:
                return False, count, supplied
            body = {
                k: v for k, v in row.items()
                if k not in ("previous_receipt_sha256", "receipt_sha256")
            }
            if digest(body) != row.get("receipt_sha256"):
                return False, count, supplied
            previous, count = supplied, count + 1
        return True, count, previous
