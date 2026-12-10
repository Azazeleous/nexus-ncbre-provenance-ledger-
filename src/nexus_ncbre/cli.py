"""Operator CLI: read-only node observation and local verification."""
import argparse
import json
import os
import sys

from .bitcoin import BitcoinCoreRPC, Header, check_expected_chain, compact_to_target
from .provenance import AppendOnlyLedger


def main():
    parser = argparse.ArgumentParser(prog="ncbre")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("node-status")
    sub.add_parser("get-template")
    verify = sub.add_parser("verify-header")
    verify.add_argument("header_hex")
    ledger = sub.add_parser("ledger-verify")
    ledger.add_argument("--path", default=os.environ.get("NCBRE_LEDGER_PATH", "./var/ncbre-ledger.jsonl"))
    args = parser.parse_args()
    try:
        if args.command == "verify-header":
            h = Header(bytes.fromhex(args.header_hex))
            target = compact_to_target(h.bits)
            print(json.dumps({"nonce": h.nonce, "hash": h.displayed_hash,
                              "target_hex": f"{target:064x}", "pow_valid": h.verify_pow(target)}, indent=2))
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
            print(json.dumps({"connected": True, "chain": info.get("chain"),
                              "blocks": info.get("blocks"), "headers": info.get("headers"),
                              "bestblockhash": info.get("bestblockhash"),
                              "difficulty": info.get("difficulty")}, indent=2))
        else:
            t = rpc.get_block_template()
            print(json.dumps({"connected": True, "chain": info.get("chain"),
                              "height": t.get("height"), "previousblockhash": t.get("previousblockhash"),
                              "bits": t.get("bits"), "curtime": t.get("curtime"),
                              "transactions": len(t.get("transactions", [])),
                              "coinbasevalue_sats": t.get("coinbasevalue")}, indent=2))
    except Exception as exc:
        print(f"ncbre: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
