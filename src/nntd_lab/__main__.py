import json
from .model import demo_graph

def main():
    print(json.dumps({"mode": "synthetic_smoke_test", **demo_graph().summary()}))

if __name__ == "__main__":
    main()
