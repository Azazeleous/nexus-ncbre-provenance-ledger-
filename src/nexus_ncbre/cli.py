"""Operator CLI: read-only node observation and bounded local verification."""
from __future__ import annotations

import argparse
import json
import os
import sys

from .bitcoin import BitcoinCoreRPC, Header, check_expected_chain, compact_to_target
from .mining import NCSVJobMetadata, NCSVNonceLane, run_stride_lane
from .provenance import AppendOnlyLedger


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ncbre", description="NEXUS NCBRE operator tools")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("node-status", help="query Bitcoin Core chain status")
    sub.add_parser("get-template", help="query live Bitcoin Core template metadata")

    verify = sub.add_parser("verify-header", help="verify an 80-byte header supplied as hex")
    verify.add_argument("header_hex")

    stride = sub.add_parser("search-stride", help="execute one bounded NCSV stride lane")
    stride.add_argument("--prefix76", required=True, help="first 76 serialized header bytes as hex")
    stride.add_argument("--target-hex", required=True, help="256-bit target as hex")
    stride.add_argument("--start", required=True, type=int)
    stride.add_argument("--end", required=True, type=int, help="exclusive uint32-space end")
    stride.add_argument("--lane-index", required=True, type=int)
    stride.add_argument("--lane-count", required=True, type=int)
    stride.add_argument("--next-nonce", type=int, help="resume from a lane-aligned checkpoint")
    stride.add_argument("--job-id", required=True)
    stride.add_argument("--arx-checkpoint-hex", required=True)
    stride.add_argument("--window-id", required=True)
    stride.add_argument("--network", choices=("main", "test", "signet", "regtest"), default="main")
    stride.add_argument("--template-id")
    stride.add_argument("--extranonce-context")
    stride.add_argument("--ledger-path", default=os.environ.get("NCBRE_LEDGER_PATH", "./var/ncbre-ledger.jsonl"))

    ledger = sub.add_parser("ledger-verify", help="verify the local receipt chain")
    ledger.add_argument("--path", default=os.environ.get("NCBRE_LEDGER_PATH", "./var/ncbre-ledger.jsonl"))

    submit = sub.add_parser("submit-block", help="submit a complete externally assembled block")
    submit.add_argument("block_hex")
    submit.add_argument("--confirm-mainnet", action="store_true",
                        help="confirm that the operator intends a mainnet submission")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        if args.command == "verify-header":
            header = Header(bytes.fromhex(args.header_hex))
            target = compact_to_target(header.bits)
            print(json.dumps({
                "nonce": header.nonce,
                "hash": header.displayed_hash,
                "target_hex": f"{target:064x}",
                "pow_valid": header.verify_pow(target),
            }, indent=2))
            return

        if args.command == "search-stride":
            metadata = NCSVJobMetadata(
                job_id=args.job_id,
                arx_checkpoint_hex=args.arx_checkpoint_hex,
                ncsv_window_id=args.window_id,
                extranonce_context=args.extranonce_context,
            )
            lane = NCSVNonceLane(
                job_id=args.job_id,
                lane_index=args.lane_index,
                lane_count=args.lane_count,
                start_nonce=args.start,
                end_nonce_exclusive=args.end,
            )
            receipt = run_stride_lane(
                bytes.fromhex(args.prefix76),
                int(args.target_hex, 16),
                metadata,
                lane,
                ledger=AppendOnlyLedger(args.ledger_path),
            )
            print(json.dumps(receipt, indent=2))
            return

        if args.command == "ledger-verify":
            result = AppendOnlyLedger(args.path).verify()
            print(json.dumps({"valid": result[0], "records": result[1], "tip": result[2]}, indent=2))
            if not result[0]:
                raise SystemExit(2)
            return

        rpc = BitcoinCoreRPC.from_env()
        info = rpc.chain_info()
        check_expected_chain(info, os.environ.get("BITCOIN_EXPECTED_CHAIN", "main"))

        if args.command == "node-status":
            print(json.dumps({
                "connected": True,
                "chain": info.get("chain"),
                "blocks": info.get("blocks"),
                "headers": info.get("headers"),
                "bestblockhash": info.get("bestblockhash"),
                "difficulty": info.get("difficulty"),
            }, indent=2))
        elif args.command == "get-template":
            template = rpc.get_block_template()
            target = compact_to_target(template["bits"])
            print(json.dumps({
                "connected": True,
                "chain": info.get("chain"),
                "height": template.get("height"),
                "previousblockhash": template.get("previousblockhash"),
                "bits": template.get("bits"),
                "target_hex": f"{target:064x}",
                "curtime": template.get("curtime"),
                "transactions": len(template.get("transactions", [])),
                "coinbasevalue_sats": template.get("coinbasevalue"),
            }, indent=2))
        elif args.command == "submit-block":
            if not args.confirm_mainnet:
                raise ValueError("pass --confirm-mainnet to confirm this operator action")
            result = rpc.submit_block(args.block_hex)
            print(json.dumps({"rpc_response": result, "chain": info.get("chain")}, indent=2))
    except Exception as exc:
        print(f"ncbre: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
