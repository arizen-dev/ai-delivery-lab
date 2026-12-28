"""One fictional CSV schema. The caller supplies the approved format explicitly."""

import csv
from io import StringIO

HEADER = ["item", "quantity"]


def count_records(text, has_header):
    """Count complete data records or return None for an unrecognized input."""
    if type(has_header) is not bool:
        return None
    reader = csv.reader(StringIO(text, newline=""), strict=True)
    try:
        if has_header and next(reader, None) != HEADER:
            return None
        count = 0
        for row in reader:
            if (
                len(row) != 2
                or not row[0].strip()
                or not row[1].isascii()
                or not row[1].isdigit()
            ):
                return None
            count += 1
        return count
    except csv.Error:
        return None


def decision(count):
    if count is None:
        return "REVIEW"
    return "ACCEPT" if count <= 100 else "REJECT"


if __name__ == "__main__":
    for header, n in [(True, 100), (False, 101), (False, 100)]:
        raw = ("item,quantity\n" if header else "") + "pear,2\n" * n
        count = count_records(raw, header)
        print(
            f"header={header} | physical lines {len(raw.splitlines())} | data {count} | {decision(count)}"
        )
