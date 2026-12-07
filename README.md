# workstation-monitor-inventory-checker

Check workstation monitors from a CSV: duplicate serial numbers, missing monitors, analogue VGA connections and missing serials, problems first.

Sample input is included (sample-monitors.csv).

## How to run

```sh
python3 main.py sample-monitors.csv
```

## Example output

```
Monitor inventory check: 7 monitors
WS-014 Dell P2419H: DUPLICATE - serial DL-1001 recorded on 2 workstations
WS-021 Dell P2419H: DUPLICATE - serial DL-1001 recorded on 2 workstations
WS-033 LG 24MP400: MISSING - monitor is recorded as missing
WS-007 Samsung S24C310: WARN - analogue VGA connection, prefer DisplayPort or HDMI
WS-009 AOC 24B2XH: WARN - no serial number recorded
WS-005 Dell P2719H: OK - 27-inch, DISPLAYPORT
WS-021 HP E24 G4: OK - 24-inch, HDMI
2 duplicate(s), 1 missing, 2 warning(s), 2 OK.
```

Standard library only. Run the tests with `python3 -m unittest discover`.
