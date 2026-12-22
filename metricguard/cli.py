import argparse
from datetime import date
import json
from pathlib import Path
from metricguard.contracts import Scenario
from metricguard.generator import generate_batch


def main():
    parser = argparse.ArgumentParser(prog="metricguard")
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("generate", help="generate one synthetic commerce batch")
    gen.add_argument("--date", required=True, type=date.fromisoformat)
    gen.add_argument("--scenario", choices=[s.value for s in Scenario], default="clean")
    gen.add_argument("--seed", type=int, default=42)
    gen.add_argument("--sessions", type=int, default=120)
    gen.add_argument("--output", default="data/generated")
    ingest = sub.add_parser("ingest", help="transactionally ingest a generated JSON batch")
    ingest.add_argument("--file", required=True)
    ingest.add_argument("--database-url", default=None)
    args = parser.parse_args()

    if args.command == "generate":
        batch = generate_batch(args.date, args.scenario, args.seed, args.sessions)
        out = Path(args.output)
        out.mkdir(parents=True, exist_ok=True)
        path = out / f"{args.date}_{args.scenario}_seed-{args.seed}.json"
        path.write_text(json.dumps(batch, indent=2), encoding="utf-8")
        print(f"Generated {path}; orders={len(batch['orders'])}; sha256={batch['metadata']['content_sha256']}")
    else:
        from metricguard.database import load_json_file
        result = load_json_file(args.file, args.database_url)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
