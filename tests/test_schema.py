import json
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).parents[1] / "src/almond_log"
SCHEMA = json.loads((ROOT / "schema/postharvest-event.schema.json").read_text())


def test_schema_is_valid_draft_2020_12() -> None:
    jsonschema.Draft202012Validator.check_schema(SCHEMA)


def test_model_events_validate() -> None:
    for event in json.loads((ROOT / "examples/model_events.json").read_text()):
        jsonschema.validate(event, SCHEMA)


@pytest.mark.parametrize(
    "bad",
    [
        {"lot": "L", "kind": "moisture_sample", "at": "2026-08-28T09:00:00Z"},
        {"lot": "L", "kind": "pre_export_check", "at": "2026-08-28T09:00:00Z"},
        {"lot": "L", "kind": "shipment", "at": "2026-08-28T09:00:00Z"},
        {"lot": "L", "kind": "drying", "at": "2026-08-28T09:00:00Z"},
        {"lot": "L", "kind": "stockpile", "at": "x", "extra": 1},
    ],
)
def test_incomplete_events_are_rejected(bad: dict[str, object]) -> None:
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, SCHEMA)
