from datetime import datetime

from almond_log.cli import main
from almond_log.records import Event, check, log_payload, quantity_payload


def e(kind: str, day: int, **kw: object) -> Event:
    return Event("L", kind, datetime(2026, 9, day), **kw)  # type: ignore[arg-type]


def test_clean_lot() -> None:
    lot = [
        e("moisture_sample", 1),
        e("stockpile", 1),
        e("monitoring", 5),
        e("pre_export_check", 9, result="pass"),
        e("shipment", 10, destination="EU"),
    ]
    assert check(lot) == []


def test_missing_sample_and_monitoring() -> None:
    found = check([e("stockpile", 1)])
    assert any("without a moisture sample" in f for f in found)
    assert any("no monitoring" in f for f in found)


def test_eu_shipment_needs_a_passed_check() -> None:
    assert any(
        "without a pre-export check" in f for f in check([e("shipment", 3, destination="EU")])
    )
    failed = [e("pre_export_check", 2, result="fail"), e("shipment", 3, destination="EU")]
    assert any("did not pass" in f for f in check(failed))
    assert check([e("shipment", 3, destination="US")]) == []


def test_kernel_limit_is_only_applied_when_given() -> None:
    lot = [e("moisture_sample", 1, kernel_moisture=7.0)]
    assert check(lot) == []
    assert any("above your limit" in f for f in check(lot, kernel_limit=6.0))


def test_payload_shapes() -> None:
    q = quantity_payload(5.4, "kernel moisture, percent", "unit-uuid")
    assert q["data"]["type"] == "quantity--standard"
    log = log_payload(e("moisture_sample", 1), ["q1"], "a1")
    assert log["data"]["type"] == "log--lab_test"
    assert log["data"]["relationships"]["quantity"]["data"][0]["id"] == "q1"
    assert log_payload(e("monitoring", 2), [], None)["data"]["type"] == "log--observation"


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "L-102" in out and "L-103" in out and "L-101" not in out
