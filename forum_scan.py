from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
import json
from typing import List

from playwright.sync_api import Page

from .config import FORUM_URL, OLD_THREAD_AGE, OLD_THREADS_CSV, OLD_THREADS_JSON


@dataclass
class ForumThread:
    title: str
    url: str
    last_activity: datetime

    @property
    def age(self):
        return datetime.now() - self.last_activity


def parse_date(date_text: str) -> datetime:
    \"\"\"Parse a date string from the forum into a datetime.

    NOTE: Adjust the parsing according to the actual format used by the site.
    This is a placeholder that assumes 'DD/MM/YYYY' or 'DD/MM/YYYY HH:MM'.
    \"\"\"

    date_text = date_text.strip()
    for fmt in (\"%d/%m/%Y %H:%M\", \"%d/%m/%Y\"):
        try:
            return datetime.strptime(date_text, fmt)
        except ValueError:
            continue
    raise ValueError(f\"Unrecognized date format: {date_text!r}\")


def scan_forum(page: Page) -> List[ForumThread]:
    \"\"\"Scan the forum page and return threads older than OLD_THREAD_AGE.

    This function only *reads* data; it does not modify anything.
    \"\"\"

    page.goto(FORUM_URL, wait_until=\"load\")

    # TODO: adjust these selectors to match the actual forum markup
    row_selector = \"table tr.thread, .foro_lista tr\"  # placeholder
    title_selector = \"a\"  # within row
    date_selector = \"td.fecha, td.date\"  # within row

    page.wait_for_timeout(1000)  # small delay to ensure table is rendered

    rows = page.query_selector_all(row_selector)
    threads: List[ForumThread] = []

    for row in rows:
        title_el = row.query_selector(title_selector)
        date_el = row.query_selector(date_selector)
        if not title_el or not date_el:
            continue

        title = (title_el.inner_text() or \"\").strip()
        href = title_el.get_attribute(\"href\") or \"\"
        if not href:
            continue

        date_text = (date_el.inner_text() or \"\").strip()
        try:
            last_activity = parse_date(date_text)
        except ValueError:
            continue

        thread = ForumThread(title=title, url=href, last_activity=last_activity)
        if thread.age > OLD_THREAD_AGE:
            threads.append(thread)

    return threads


def export_old_threads(threads: List[ForumThread]) -> None:
    \"\"\"Export old threads to CSV and JSON reports.\"\"\"

    # CSV
    import csv

    with OLD_THREADS_CSV.open(\"w\", newline=\"\", encoding=\"utf-8\") as f:
        writer = csv.writer(f)
        writer.writerow([\"title\", \"url\", \"last_activity\", \"age_days\"])
        for t in threads:
            writer.writerow(
                [
                    t.title,
                    t.url,
                    t.last_activity.isoformat(sep=\" \"),
                    round(t.age.days + t.age.seconds / 86400, 2),
                ]
            )

    # JSON
    serializable = []
    for t in threads:
        d = asdict(t)
        d[\"last_activity\"] = t.last_activity.isoformat()
        d[\"age_days\"] = round(t.age.days + t.age.seconds / 86400, 2)
        serializable.append(d)

    with OLD_THREADS_JSON.open(\"w\", encoding=\"utf-8\") as f:
        json.dump(serializable, f, ensure_ascii=False, indent=2)

