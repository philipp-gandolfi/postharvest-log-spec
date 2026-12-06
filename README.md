# postharvest-log-spec

[![tests](https://github.com/philipp-gandolfi/postharvest-log-spec/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/postharvest-log-spec/actions/workflows/tests.yml)

**A buyer cannot eat a production target: the nuts have to arrive in usable condition. postharvest-log-spec defines the record as a JSON Schema and checks each lot after harvest, from moisture sampling before stockpiling to the pre-export check before an EU shipment, and writes the events as farmOS logs.**

Independent open-source project. Not affiliated with or endorsed by farmOS, the Almond Board of California or the USDA. Moisture limits are yours to set; this is not food-safety advice.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/postharvest-log-spec?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `almond-log demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/postharvest-log-spec
cd postharvest-log-spec
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
almond-log demo
```

## What you will see

```text
MODEL data: three invented lots; kernel limit 6.0 percent set for the demo only.
- L-102: stockpiled without a moisture sample first.
- L-102: kernel moisture 6.8% above your limit of 6.0% on 2026-09-06.
- L-103: no monitoring recorded after stockpiling.
- L-103: EU shipment without a pre-export check before dispatch.
4 findings
```

## The problem

Too much moisture in a stockpile can damage quality and encourage molds, including those that produce aflatoxin, which puts export shipments at risk. The Almond Board of California advises sampling moisture before stockpiling and monitoring afterwards, and runs a voluntary pre-export check program for EU consignments. A handler needs a record that shows each step happened in order.

## What it does

- `schema/postharvest-event.schema.json` (JSON Schema 2020-12): one event per object, with kernel and hull moisture for samples, a pass or fail result for the pre-export check and a destination for the shipment. Moisture limits are deliberately not in the schema.
- `almond-log check lots.csv --kernel-limit 6.0` reads lot events (`moisture_sample`, `stockpile`, `monitoring`, `pre_export_check`, `shipment`) and reports lots stockpiled without a prior moisture sample, lots without monitoring after stockpiling, readings above **your** limit, and EU shipments without a passed pre-export check before dispatch.
- `almond-log payloads lots.csv` prints farmOS 2.x JSON:API documents: a `log--lab_test` for samples and pre-export checks, a `log--observation` for the rest, and `quantity--standard` records for moisture readings, ready to post to a farmOS instance.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

No Drupal module: a farmOS module would come only if the farmOS maintainers want one. The payloads follow the farmOS 2.x JSON:API documentation and have not yet been posted to a live farmOS instance from this repository. The timeline rules are a minimal reading of the published practice; a handler's own quality plan decides. The demo lots are invented.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/postharvest-log-spec`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
