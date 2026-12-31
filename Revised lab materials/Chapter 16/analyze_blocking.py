
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path


def load_edges(path):
    graph = defaultdict(set)

    with path.open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)

        required = {"waiting_pid", "blocking_pid"}

        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Missing required CSV columns")

        for row in reader:
            waiting = int(row["waiting_pid"])
            blocking = int(row["blocking_pid"])

            if waiting <= 0 or blocking <= 0:
                raise ValueError(
                    "This utility requires positive backend PIDs"
                )

            graph[blocking].add(waiting)

    return graph


def downstream(graph, start):
    visited = set()
    pending = list(graph.get(start, ()))

    while pending:
        node = pending.pop()

        if node in visited:
            continue

        visited.add(node)
        pending.extend(graph.get(node, ()))

    return visited


def main():
    parser = argparse.ArgumentParser(
        description="Analyze captured database blocking edges"
    )
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()

    try:
        graph = load_edges(args.csv_file)
    except (OSError, ValueError, TypeError, csv.Error) as exc:
        print(f"Evidence error: {exc}", file=sys.stderr)
        return 2

    nodes = set(graph)

    for children in graph.values():
        nodes.update(children)

    print("Backend blocking analysis")
    print("-------------------------")
    print(f"Observed backends: {len(nodes)}")
    print(
        "Observed blocking edges:",
        sum(len(children) for children in graph.values()),
    )

    cycle_nodes = set()

    for pid in sorted(graph):
        affected = downstream(graph, pid)

        if pid in affected:
            cycle_nodes.add(pid)

        affected.discard(pid)

        print(
            f"PID {pid}: "
            f"direct={len(graph[pid])} "
            f"downstream={len(affected)}"
        )

    if cycle_nodes:
        print(
            "Cycle participants:",
            ", ".join(map(str, sorted(cycle_nodes))),
        )
    else:
        print("No cycle found in supplied edges")

    return 0


if __name__ == "__main__":
    sys.exit(main())
