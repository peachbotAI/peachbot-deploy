from typing import List, Dict


def parse_runtime_log(file_path: str) -> List[Dict]:
    events = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                parts = line.strip().split(" ")

                event = {
                    "timestamp": parts[0].strip("[]") + " " + parts[1].strip("[]"),
                    "node": parts[2].split("=")[1],
                    "value": float(parts[3].split("=")[1]),
                    "decision": parts[4].split("=")[1],
                    "status": parts[5].split("=")[1],
                }

                events.append(event)

            except Exception:
                continue

    return events


def group_by_cycle(events: List[Dict], nodes_per_cycle: int = 3):
    cycles = []

    for i in range(0, len(events), nodes_per_cycle):
        cycles.append(events[i:i + nodes_per_cycle])

    return cycles