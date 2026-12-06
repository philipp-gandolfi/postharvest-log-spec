"""Lot events after harvest, a timeline check, and farmOS JSON:API payloads.

The check follows the practice the Almond Board of California describes for growers and
handlers: sample moisture before stockpiling, keep monitoring after, and, for consignments to
the European Union, complete the voluntary pre-export check before dispatch. Moisture limits
are inputs; the tool does not set them.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

KINDS = {"moisture_sample", "stockpile", "monitoring", "pre_export_check", "shipment"}


@dataclass(frozen=True)
class Event:
    lot: str
    kind: str
    at: datetime
    kernel_moisture: float | None = None
    hull_moisture: float | None = None
    result: str = ""
    destination: str = ""


def read(path: Path) -> list[Event]:
    out = []
    with path.open(newline="") as handle:
        for i, r in enumerate(csv.DictReader(handle), start=2):
            if r["kind"] not in KINDS:
                raise ValueError(f"line {i}: unknown kind {r['kind']!r}")
            out.append(
                Event(
                    lot=r["lot"],
                    kind=r["kind"],
                    at=datetime.fromisoformat(r["at"]),
                    kernel_moisture=float(r["kernel_moisture"])
                    if r.get("kernel_moisture")
                    else None,
                    hull_moisture=float(r["hull_moisture"]) if r.get("hull_moisture") else None,
                    result=r.get("result", ""),
                    destination=r.get("destination", ""),
                )
            )
    return sorted(out, key=lambda e: (e.lot, e.at))


def check(events: list[Event], kernel_limit: float | None = None) -> list[str]:
    findings: list[str] = []
    lots = sorted({e.lot for e in events})
    for lot in lots:
        ev = [e for e in events if e.lot == lot]
        stockpiled = [e for e in ev if e.kind == "stockpile"]
        if stockpiled:
            first = stockpiled[0].at
            if not any(e.kind == "moisture_sample" and e.at <= first for e in ev):
                findings.append(f"{lot}: stockpiled without a moisture sample first.")
            if not any(e.kind == "monitoring" and e.at > first for e in ev):
                findings.append(f"{lot}: no monitoring recorded after stockpiling.")
        if kernel_limit is not None:
            for e in ev:
                if e.kernel_moisture is not None and e.kernel_moisture > kernel_limit:
                    findings.append(
                        f"{lot}: kernel moisture {e.kernel_moisture}% above your limit of "
                        f"{kernel_limit}% on {e.at:%Y-%m-%d}."
                    )
        for ship in (e for e in ev if e.kind == "shipment" and e.destination == "EU"):
            ok = [e for e in ev if e.kind == "pre_export_check" and e.at <= ship.at]
            if not ok:
                findings.append(f"{lot}: EU shipment without a pre-export check before dispatch.")
            elif ok[-1].result.lower() != "pass":
                findings.append(f"{lot}: EU shipment after a pre-export check that did not pass.")
    return findings


def quantity_payload(value: float, label: str, unit_term_id: str) -> dict[str, Any]:
    """A farmOS 2.x standard quantity (JSON:API document)."""
    return {
        "data": {
            "type": "quantity--standard",
            "attributes": {"value": {"decimal": f"{value}"}, "measure": "ratio", "label": label},
            "relationships": {
                "units": {"data": {"type": "taxonomy_term--unit", "id": unit_term_id}}
            },
        }
    }


def log_payload(e: Event, quantity_ids: list[str], asset_id: str | None) -> dict[str, Any]:
    """A farmOS 2.x log for one event: lab_test for samples and checks, observation otherwise."""
    log_type = "lab_test" if e.kind in {"moisture_sample", "pre_export_check"} else "observation"
    relationships: dict[str, Any] = {
        "quantity": {"data": [{"type": "quantity--standard", "id": q} for q in quantity_ids]}
    }
    if asset_id:
        relationships["asset"] = {"data": [{"type": "asset--structure", "id": asset_id}]}
    notes = f"Lot {e.lot}: {e.kind.replace('_', ' ')}"
    if e.result:
        notes += f", result {e.result}"
    if e.destination:
        notes += f", destination {e.destination}"
    return {
        "data": {
            "type": f"log--{log_type}",
            "attributes": {
                "name": f"{e.lot} {e.kind.replace('_', ' ')}",
                "timestamp": e.at.isoformat(),
                "status": "done",
                "notes": {"value": notes, "format": "default"},
            },
            "relationships": relationships,
        }
    }
