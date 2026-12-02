"""Stage the Streamlit dashboard and its 2024-onward inputs for GitHub Pages."""

import argparse
import csv
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = Path("data/nsw_crash_data_clean.csv")


def copy_recent_crashes(source: Path, target: Path) -> int:
    count = 0
    with source.open(encoding="utf-8-sig", newline="") as incoming, target.open(
        "w", encoding="utf-8", newline=""
    ) as outgoing:
        reader = csv.reader(incoming)
        writer = csv.writer(outgoing, lineterminator="\n")
        header = next(reader)
        year_index = header.index("year_of_crash")
        writer.writerow(header)
        for row in reader:
            if not row:
                continue
            try:
                year = float(row[year_index])
            except ValueError:
                continue
            if year >= 2024:
                writer.writerow(row)
                count += 1
    return count


def build(destination: Path) -> None:
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError(f"Output already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="dashboard-pages-", dir=destination.parent) as tmp:
        staged = Path(tmp) / "site"
        shutil.copytree(ROOT / "web", staged)
        for filename in ("app.py", "utils.py"):
            shutil.copy2(ROOT / filename, staged / filename)
        (staged / "tabs").mkdir()
        for module in (ROOT / "tabs").glob("*.py"):
            shutil.copy2(module, staged / "tabs" / module.name)
        (staged / "data").mkdir()
        count = copy_recent_crashes(ROOT / DATA_FILE, staged / DATA_FILE)
        if not count:
            raise ValueError("The dashboard needs crash records from 2024 onward.")
        (staged / ".nojekyll").touch()
        staged.rename(destination)
    print(f"Staged {count:,} crash records in {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination)
