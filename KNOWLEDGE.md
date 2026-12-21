# OpenDKR knowledge proposal 0.1

See the [implementation plan](docs/knowledge-plan.md) and [Atlas and History Engine comparison](examples/comparison.md).

Start with the [specification](dkr/knowledge/policy.knowledge.md) and [three example use cases](examples/USE_CASES.md). This additive proposal keeps the installation rules under dkr/ and leaves existing routing unchanged. The examples are fictional and portable.

From this directory use Python 3.10 or later.

```sh
python3 -m unittest discover -s tests -v
python3 dkr/knowledge/model.py examples/atlas/knowledge.json
python3 dkr/knowledge/model.py examples/atlas/knowledge.json estimate
python3 dkr/knowledge/model.py examples/history/knowledge.json scene
python3 -m dkr.knowledge.compare examples/atlas/knowledge.json examples/history/knowledge.json --left-root estimate --right-root scene
python3 dkr/knowledge/model.py examples/software/knowledge.json APP-CSV-LIMIT-UC-001 result
```

The default-profile validator and pack builder use the standard library. Install jsonschema for the independent Draft 2020-12 test. Without it one test skips. Validation inspects structure, identity, links and policy. Runtime authorization, content resolution and acceptance verdicts belong to the host.
