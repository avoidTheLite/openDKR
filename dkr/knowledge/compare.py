"""Describe how two independent OpenDKR views use the same knowledge rules."""
import argparse
import json
from collections import Counter
from urllib.parse import urlsplit

from .model import pack, read, validate


def counts(values):
    return dict(sorted(Counter(values).items()))


def storage(record):
    content = record["content"]
    return urlsplit(content["ref"]).scheme if "ref" in content else "inline"


def usage(doc, roots):
    nodes = validate(doc)
    links = doc["links"]
    connected = {link[k] for link in links for k in ("from", "to")}
    result = {
        "records": len(nodes),
        "kinds": counts(r["kind"] for r in nodes.values()),
        "storage": counts(storage(r) for r in nodes.values()),
        "standalone": len(nodes.keys() - connected),
        "relations": counts(link["rel"] for link in links),
        "basis": counts(link["basis"] for link in links),
        "record_metadata": counts(k for r in nodes.values() for k in r.get("meta", {})),
        "link_metadata": counts(k for link in links for k in link.get("meta", {})),
    }
    if roots:
        view = pack(doc, roots)
        result["selection"] = {
            "roots": view["roots"],
            "included": [r["id"] for r in view["records"]],
            "outside": view["outside"],
            "links": view["links"],
        }
    return result


def compare(left, right, left_roots=(), right_roots=()):
    # Each view has its own identity scope, including when IDs happen to match.
    return {"left": usage(left, left_roots), "right": usage(right, right_roots)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--left-root", action="append")
    parser.add_argument("--right-root", action="append")
    args = parser.parse_args()
    try:
        report = compare(read(args.left), read(args.right), args.left_root, args.right_root)
        print(json.dumps(report, indent=2))
    except (ValueError, TypeError, OSError) as err:
        parser.error(str(err))
