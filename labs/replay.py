"""SQLite transaction and replay, not a PostgreSQL failover emulator."""
import json
import sqlite3


def replay(conflict=False):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE ledger (opportunity TEXT PRIMARY KEY, amount INTEGER NOT NULL)")
        inputs = [(f"source-{i}@2030-01-01T12:00:00Z", i) for i in range(1, 11)]
        attempts = inputs + inputs[:3] + ([(inputs[0][0], 99)] if conflict else [])
        repeats = 0
        conflicts = []
        for key, amount in attempts:
            with db:
                inserted = db.execute(
                    "INSERT INTO ledger VALUES (?, ?) ON CONFLICT(opportunity) DO NOTHING",
                    (key, amount),
                ).rowcount
                if not inserted:
                    stored = db.execute("SELECT amount FROM ledger WHERE opportunity = ?", (key,)).fetchone()[0]
                    if amount != stored:
                        conflicts.append(key)
                    else:
                        repeats += 1
        rows, total = db.execute("SELECT COUNT(*), SUM(amount) FROM ledger").fetchone()
        return {"keys": rows, "total": total, "identical_retries": repeats, "conflicts": conflicts}
    finally:
        db.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conflict", action="store_true")
    print(json.dumps(replay(parser.parse_args().conflict)))
