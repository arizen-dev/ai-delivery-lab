"""Compare declared cohorts within one export, without estimating missing times."""

from collections import Counter, defaultdict
from statistics import median

from .inputs import instant, read_json, read_text, token


def github_rows(path):
    items = read_json(path)
    if type(items) is not list:
        raise ValueError("expected an array of merged pull requests")
    for item in items:
        if (
            not isinstance(item, dict)
            or type(item.get("number")) is not int
            or item["number"] <= 0
        ):
            raise ValueError("each PR needs a positive integer number")
        labels = item.get("labels")
        cohorts = set()
        if isinstance(labels, list):
            names = [
                entry.get("name") if isinstance(entry, dict) else entry
                for entry in labels
            ]
            if all(token(name) for name in names):
                cohorts = set(names) & {"ai-assisted", "baseline"}
        cohort = next(iter(cohorts)) if len(cohorts) == 1 else None
        reviewers = set()
        reviews = item.get("reviews")
        complete = isinstance(reviews, list)
        rework = False
        for review in reviews if complete else []:
            author = review.get("author") if isinstance(review, dict) else None
            login = author.get("login") if isinstance(author, dict) else None
            if token(login):
                reviewers.add(login.casefold())
            else:
                complete = False
            state = review.get("state") if isinstance(review, dict) else None
            if state not in ("APPROVED", "COMMENTED", "CHANGES_REQUESTED", "DISMISSED"):
                complete = False
            rework |= state == "CHANGES_REQUESTED"
        yield (
            item["number"],
            item.get("createdAt"),
            item.get("mergedAt"),
            cohort,
            reviewers,
            rework if complete else None,
        )


def single(data, name):
    values = data[name]
    return values[0] if len(values) == 1 else None


def git_rows(path):
    """Read an export, never invoke Git or interpret commit text as a command."""
    for line in read_text(path).splitlines():
        fields = line.split("\t")
        if len(fields) < 3 or not token(fields[0]):
            raise ValueError(
                "expected tab-separated merge ID, commit time and trailers"
            )
        key, merged, *trailers = fields
        data = defaultdict(list)
        for trailer in trailers:
            name, sep, value = trailer.partition(":")
            if sep:
                data[name.strip().casefold()].append(value.strip())

        cohort = {"yes": "ai-assisted", "no": "baseline"}.get(
            single(data, "ai-assisted")
        )
        reviewers = {v.casefold() for v in data["reviewed-by"] if token(v)}
        rework = {"yes": True, "no": False}.get(single(data, "rework"))
        if not reviewers or not all(token(v) for v in data["reviewed-by"]):
            rework = None
        yield key, single(data, "pr-opened-at"), merged, cohort, reviewers, rework


def audit(rows, ceiling):
    if ceiling < 1:
        raise ValueError("reviewer ceiling must be positive")
    seen, load, cohorts = set(), Counter(), Counter()
    hours, changes, known = defaultdict(list), Counter(), Counter()
    incomplete = unreviewed = 0
    for key, opened, merged, cohort, reviewers, rework in rows:
        if key in seen:
            raise ValueError("duplicate PR or merge ID")
        seen.add(key)
        load.update(reviewers)
        unreviewed += not reviewers
        cohorts[cohort] += 1
        try:
            elapsed = (instant(merged) - instant(opened)).total_seconds()
        except ValueError:
            elapsed = -1
        if elapsed >= 0:
            hours[cohort].append(elapsed / 3600)
        if rework is not None:
            known[cohort] += 1
            changes[cohort] += rework
        incomplete += cohort is None or elapsed < 0 or rework is None
    if not seen:
        raise ValueError("empty export")
    peak = max(load.values(), default=0)
    over = sum(n > ceiling for n in load.values())
    print(
        f"PRs {len(seen)} | busiest reviewer {peak}/{ceiling} PRs | over ceiling {over}/{len(load)} reviewers"
    )
    print(
        f"No named reviewer {unreviewed} | incomplete rows {incomplete} | unclassified {cohorts[None]}"
    )
    for name in ("baseline", "ai-assisted"):
        values = hours[name]
        cycle = f"{median(values):.2f} h" if values else "unknown"
        print(
            f"{name} | PRs {cohorts[name]} | median cycle {cycle} (n={len(values)})"
            f" | rework {changes[name]}/{known[name]}"
        )
    if over:
        print("HOLD | reviewer ceiling exceeded")
        return 1
    if incomplete or not cohorts["baseline"] or not cohorts["ai-assisted"]:
        print("INCONCLUSIVE | check both cohort labels, timestamps and review evidence")
        return 2
    print("PASS | observed review load fits the ceiling")
    return 0
