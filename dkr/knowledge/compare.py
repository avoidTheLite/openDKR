"""Compare two independently validated catalogs without fetching their content."""
import argparse
import json
from collections import Counter, defaultdict

from .model import read, validate


def summarize(doc):
    nodes = validate(doc)
    incoming = defaultdict(list)
    for link in doc["links"]:
        owner = nodes[link["from"]]
        value = owner["content"].get("value")
        status = owner.get("meta", {}).get("status")
        if status is None and isinstance(value, dict):
            status = value.get("status")
        incoming[link["to"]].append({
            "from": owner["id"],
            "relation": link["rel"],
            "basis": link["basis"],
            "status": status,
            "context": link.get("meta", {}),
        })

    refs = defaultdict(list)
    for ident in sorted(nodes):
        content = nodes[ident]["content"]
        if "ref" in content:
            refs[content["ref"]].append({
                "id": ident,
                "revision": content["revision"],
                "selector": content.get("selector"),
                "incoming": sorted(incoming[ident], key=lambda edge: edge["from"]),
            })

    counts = {
        "records": len(nodes),
        "links": len(doc["links"]),
        "inline": sum("value" in r["content"] for r in nodes.values()),
        "locators": len(refs),
        "kinds": dict(sorted(Counter(r["kind"] for r in nodes.values()).items())),
    }
    return counts, refs


def compare(left, right):
    left_counts, a = summarize(left)
    right_counts, b = summarize(right)
    shared = []
    for ref in sorted(a.keys() & b.keys()):
        # Group by address. A database can have many selectors on either side.
        # Never infer identity from a matching URL or a local revision label.
        def keys(entries):
            return {(e["revision"], e["selector"]) for e in entries
                    if e["revision"] != "unversioned"}

        common = keys(a[ref]) & keys(b[ref])
        shared.append({
            "ref": ref,
            "left": a[ref],
            "right": b[ref],
            "matching_coordinates": [
                {"revision": rev, "selector": selector}
                for rev, selector in sorted(common, key=lambda x: (x[0], x[1] or ""))
            ],
        })
    return {"left": left_counts, "right": right_counts, "shared_locators": shared}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left")
    parser.add_argument("right")
    args = parser.parse_args()
    try:
        print(json.dumps(compare(read(args.left), read(args.right)), indent=2))
    except (ValueError, TypeError, OSError) as err:
        parser.error(str(err))
