"""NCSV-1 stride coordinator and unified mining provenance receipts.

Stride lanes partition a finite nonce interval as n(i,k) = n0 + i + kL.
ARX checkpoint and extranonce context are metadata; neither is packed into the
Bitcoin uint32 nonce or allowed to alter consensus-critical header bytes.
"""
from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass

from .bitcoin import Header, search_nonce_stride
from .model_profile import ModelProfile
from .provenance import AppendOnlyLedger, make_receipt


@dataclass(frozen=True)
class NCSVJobMetadata:
    job_id: str
    arx_checkpoint_hex: str
    ncsv_window_id: str
    extranonce_context: str | None = None
    network: str = "main"
    template_id: str | None = None

    def __post_init__(self) -> None:
        if not self.job_id or not self.ncsv_window_id:
            raise ValueError("job_id and ncsv_window_id are required")
        if self.network not in {"main", "test", "signet", "regtest"}:
            raise ValueError("network must be main, test, signet, or regtest")
        if not self.arx_checkpoint_hex:
            raise ValueError("ARX checkpoint hex is required")
        try:
            bytes.fromhex(self.arx_checkpoint_hex)
        except ValueError as exc:
            raise ValueError("ARX checkpoint must be valid hexadecimal") from exc

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class NCSVNonceLane:
    job_id: str
    lane_index: int
    lane_count: int
    start_nonce: int
    end_nonce_exclusive: int
    next_nonce: int | None = None

    def __post_init__(self) -> None:
        if not self.job_id:
            raise ValueError("job_id is required")
        if self.lane_count <= 0 or not 0 <= self.lane_index < self.lane_count:
            raise ValueError("lane_index must be within a positive lane_count")
        if not 0 <= self.start_nonce < self.end_nonce_exclusive <= 1 << 32:
            raise ValueError("lane interval must be a non-empty uint32 interval")
        first = self.start_nonce + self.lane_index
        cursor = first if self.next_nonce is None else self.next_nonce
        if cursor < first or (cursor - first) % self.lane_count:
            raise ValueError("next_nonce is not aligned to this stride lane")
        if cursor > self.end_nonce_exclusive + self.lane_count - 1:
            raise ValueError("next_nonce lies beyond the lane exhaustion boundary")
        object.__setattr__(self, "next_nonce", cursor)

    @property
    def lane_id(self) -> str:
        return f"{self.job_id}:lane-{self.lane_index:04d}-of-{self.lane_count:04d}"


def allocate_stride_lanes(
    job_id: str, start_nonce: int, end_nonce_exclusive: int, lane_count: int
) -> list[NCSVNonceLane]:
    """Allocate non-overlapping interleaved lanes that exactly cover the interval."""
    if not job_id:
        raise ValueError("job_id is required")
    if not 0 <= start_nonce < end_nonce_exclusive <= 1 << 32:
        raise ValueError("search interval must be a non-empty uint32 interval")
    if not 1 <= lane_count <= end_nonce_exclusive - start_nonce:
        raise ValueError("lane_count must fit within the requested nonce interval")
    return [
        NCSVNonceLane(
            job_id=job_id,
            lane_index=index,
            lane_count=lane_count,
            start_nonce=start_nonce,
            end_nonce_exclusive=end_nonce_exclusive,
        )
        for index in range(lane_count)
    ]


def run_stride_lane(
    header_prefix76: bytes,
    target: int,
    metadata: NCSVJobMetadata,
    lane: NCSVNonceLane,
    model_profile: ModelProfile | None = None,
    ledger: AppendOnlyLedger | None = None,
) -> dict:
    """Run one resumable NCSV lane and independently verify any candidate header."""
    if lane.job_id != metadata.job_id:
        raise ValueError("lane and job metadata IDs do not match")
    result = search_nonce_stride(
        prefix76=header_prefix76,
        start_nonce=lane.start_nonce,
        end_nonce_exclusive=lane.end_nonce_exclusive,
        lane_index=lane.lane_index,
        lane_count=lane.lane_count,
        target=target,
        next_nonce=lane.next_nonce,
    )
    candidate_verified = False
    if result.nonce is not None:
        header = Header(header_prefix76 + result.nonce.to_bytes(4, "little"))
        candidate_verified = header.verify_pow(target)

    payload = {
        "schema": "NCBRE_MINING_FRAME_V1",
        "algorithm": "SHA256D",
        "job_metadata": metadata.to_dict(),
        "network": metadata.network,
        "template_id": metadata.template_id,
        "header_prefix_hex": header_prefix76.hex(),
        "header_prefix_sha256": hashlib.sha256(header_prefix76).hexdigest(),
        "target_hex": f"{target:064x}",
        "lane": {
            "lane_id": lane.lane_id,
            "lane_index": lane.lane_index,
            "lane_count": lane.lane_count,
            "start_nonce": lane.start_nonce,
            "end_nonce_exclusive": lane.end_nonce_exclusive,
            "next_nonce": result.next_nonce,
        },
        "hashes_checked": result.hashes_checked,
        "candidate_nonce": result.nonce,
        "candidate_hash": result.digest_display,
        "candidate_header_hex": (header_prefix76 + result.nonce.to_bytes(4, "little")).hex() if result.nonce is not None else None,
        "candidate_verified": candidate_verified,
        "model_profile": model_profile.receipt() if model_profile else None,
    }
    if result.nonce is None:
        event_type = "ncbre.lane.completed"
    elif candidate_verified:
        event_type = "ncbre.candidate.verified"
    else:
        event_type = "ncbre.candidate.verification_failed"

    if ledger is not None:
        return ledger.append(event_type, payload)
    return make_receipt(event_type, payload)
