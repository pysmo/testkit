"""Compute the ICCS fixture's predicted-P arrivals and write `predicted_p.py`.

P comes from pysmo's `travel_times`, at the `haversine` distance from the
USGS event to each station in `STATIONS`. Run only to re-cut the bundle,
never as part of a routine regeneration, which reads the pinned table
instead:

    cd scripts/iccs_events && uv run python pin_predicted_p.py
"""

from pathlib import Path

from fetch_iccs_events import EVENT_STATIONS, EVENTS, STATIONS, _fetch_event

from pysmo.tools.azdist import haversine
from pysmo.tools.traveltime import travel_times

TABLE_PATH = Path(__file__).parent / "predicted_p.py"

HEADER = '''"""Pinned predicted-P arrivals for the ICCS/MCCC array fixture.

Written by `pin_predicted_p.py`, not by hand. One entry per station of each
event, keyed by `(event label, "NETWORK.STATION")`. `fetch_iccs_events.py`
writes these into each SAC as `t0` (the initial pick) and anchors the fetch
window on them (`t0 - 2 min` to `t0 + 3 min`).
"""

PREDICTED_P: dict[tuple[str, str], str] = {'''


def main() -> None:
    lines = [HEADER]
    for spec in EVENTS:
        event = _fetch_event(spec.usgs_eventid)
        lines.append(f"    # {spec.label}")
        for key in EVENT_STATIONS[spec.label]:
            distance = haversine(event, STATIONS[key])
            p = travel_times(depth=event.depth, distance=distance, phases=["P"])["P"]
            iso = (event.time + p).round("us").isoformat()
            lines.append(f'    ("{spec.label}", "{key}"): "{iso}",')
    lines.append("}\n")
    TABLE_PATH.write_text("\n".join(lines))
    print(f"wrote {TABLE_PATH}")


if __name__ == "__main__":
    main()
