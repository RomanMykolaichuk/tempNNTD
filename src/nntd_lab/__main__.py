import argparse
import json
from pathlib import Path
from .model import demo_graph
from .examples import CASES, example

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--export-dir", type=Path)
    args = parser.parse_args()
    g = example(args.case) if args.case else demo_graph()
    g.validate()
    if args.export_dir:
        args.export_dir.mkdir(parents=True, exist_ok=True)
        name = args.case or "demo"
        g.to_json(args.export_dir / f"{name}.json")
        g.to_graphml(args.export_dir / f"{name}.graphml")
    print(json.dumps({"mode": "synthetic_smoke_test", **g.summary()}))

if __name__ == "__main__":
    main()
