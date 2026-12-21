"""Portable OpenDKR knowledge proposal. No content resolver or network access."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit, unquote

RULES = json.loads(Path(__file__).with_name("rules.json").read_text())

def check(ok, message):
    if not ok:
        raise ValueError(message)

def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)

def text(value):
    return isinstance(value, str) and bool(value.strip())

def fields(obj, required, optional=()):
    check(isinstance(obj, dict) and set(required) <= obj.keys() <= set(required) | set(optional),
          f"Expected {required}, optional {optional}")

def unique(pairs):
    result = {}
    for k, v in pairs:
        check(k not in result, f"Repeated key {k}")
        result[k] = v
    return result

def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"), object_pairs_hook=unique)

def validate(doc, rules=RULES):
    canonical(doc)
    fields(doc, ["version", "records", "links"])
    check(doc["version"] == rules["version"], "Unsupported version")
    check(isinstance(doc["records"], list) and doc["records"], "Expected records")
    check(isinstance(doc["links"], list), "Expected link list")
    nodes, owners = {}, {}
    for r in doc["records"]:
        fields(r, ["id","kind","title","domain","content"], ["meta"])
        i = r["id"]
        check(text(i) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]*", i) and i not in nodes, f"Invalid or duplicate ID {i}")
        check(r["kind"] in rules["kinds"] and text(r["title"]) and text(r["domain"]), f"Record {i}")
        check(isinstance(r.get("meta", {}), dict), "Invalid metadata")
        c = r["content"]
        check(isinstance(c,dict), "Invalid content")
        if "value" in c:
            fields(c, ["value"])
            check(len(canonical(c["value"]).encode()) <= rules["inlineBytes"], f"Inline budget exceeded for {i}")
        else:
            fields(c, ["ref","revision"], ["selector"])
            check(all(text(v) for v in c.values()), "Empty reference field")
            u = urlsplit(c["ref"])
            check(u.scheme in rules["schemes"] and u.hostname and u.username is None and not u.fragment
                  and not u.query and not re.search(r"[\\\s?#]", c["ref"])
                  and ".." not in unquote(u.path).split("/"), f"Invalid locator for {i}")
            key = (c["ref"], c["revision"], c.get("selector"))
            check(key not in owners, f"Reference already owned by {owners.get(key)}")
            owners[key] = i
        nodes[i] = r
    seen = set()
    for link in doc["links"]:
        fields(link, ["from","rel","to","basis"], ["meta"])
        a, b, rel = link["from"], link["to"], link["rel"]
        check(a in nodes and b in nodes and a != b, f"Invalid edge {a} to {b}")
        check(rel in rules["relations"] and link["basis"] in ["declared","derived","discovered"], "Unknown relationship")
        check(isinstance(link.get("meta",{}),dict), "Invalid link metadata")
        key = (a,rel,b,canonical(link.get("meta",{})))
        check(key not in seen, "Duplicate edge")
        seen.add(key)
    for rel in rules["acyclic"]:
        children = {i: [] for i in nodes}
        for e in doc["links"]:
            if e["rel"] == rel:
                children[e["from"]].append(e["to"])
        active, done = set(), set()
        def visit(i):
            check(i not in active, f"{rel} cycle at {i}")
            if i not in done:
                active.add(i)
                for child in children[i]:
                    visit(child)
                active.remove(i)
                done.add(i)
        for i in nodes:
            visit(i)
    return nodes

def pack(doc, roots, rules=RULES):
    nodes = validate(doc, rules)
    check(roots and all(i in nodes for i in roots), "Unknown or empty root selection")
    pending, included = list(roots), set()
    edges = {i: [] for i in nodes}
    for e in doc["links"]:
        edges[e["from"]].append(e)
    while pending:
        i = pending.pop()
        if i in included:
            continue
        included.add(i)
        for e in edges[i]:
            if e["basis"] != "discovered" and e["rel"] in rules["follow"]:
                pending.append(e["to"])
    # Keep cross-boundary links visible without pulling other records.
    links = [e for e in doc["links"] if e["from"] in included]
    return {"pack_type":"content", "roots":sorted(set(roots)),
            "records":[nodes[i] for i in sorted(included)],
            "links":sorted(links,key=canonical),
            "outside":sorted({e["to"] for e in links} - included)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("roots", nargs="*")
    args = parser.parse_args()
    try:
        doc = read(args.file)
        print(json.dumps(pack(doc,args.roots) if args.roots else {"valid":True,"records":len(validate(doc))},indent=2))
    except (ValueError,TypeError,OSError) as err:
        parser.error(str(err))
