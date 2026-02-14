from __future__ import annotations

from dataclasses import dataclass, asdict
import csv
import json
from typing import List

from playwright.sync_api import Page

from .config import STUDENTS_URL, COMPLETED_STUDENTS_CSV, COMPLETED_STUDENTS_JSON


@dataclass
class StudentRecord:
    name: str
    identifier: str | None
    status_text: str
    progress_percent: int | None

    @property
    def completed(self) -> bool:
        text = self.status_text.lower()
        if any(word in text for word in (\"completado\", \"completed\", \"finalizado\")):
            return True
        if self.progress_percent is not None and self.progress_percent >= 100:
            return True
        return False


def _parse_percent(text: str) -> int | None:
    text = text.strip().replace(\"%\", \"\")
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        return None


def scan_students(page: Page) -> List[StudentRecord]:
    \"\"\"Scan students page and return all students marked as completed.\"\"\"

    page.goto(STUDENTS_URL, wait_until=\"load\")

    # TODO: adjust selectors to match the actual students/progress table
    row_selector = \"table tr.alumno, .alumnos tr\"  # placeholder
    name_selector = \"td.nombre, td.name\"
    id_selector = \"td.id, td.username\"
    status_selector = \"td.estado, td.status\"
    progress_selector = \"td.progreso, td.progress\"

    page.wait_for_timeout(1000)

    rows = page.query_selector_all(row_selector)
    completed: List[StudentRecord] = []

    for row in rows:
        name_el = row.query_selector(name_selector)
        if not name_el:
            continue
        name = (name_el.inner_text() or \"\").strip()

        id_el = row.query_selector(id_selector)
        identifier = (id_el.inner_text().strip() if id_el else None) or None

        status_el = row.query_selector(status_selector)
        status_text = (status_el.inner_text() or \"\").strip() if status_el else \"\"

        progress_el = row.query_selector(progress_selector)
        progress_text = (progress_el.inner_text() or \"\").strip() if progress_el else \"\"
        progress_percent = _parse_percent(progress_text)

        record = StudentRecord(
            name=name,
            identifier=identifier,
            status_text=status_text,
            progress_percent=progress_percent,
        )
        if record.completed:
            completed.append(record)

    return completed


def export_completed_students(students: List[StudentRecord]) -> None:
    \"\"\"Export completed students list to CSV and JSON.\"\"\"

    with COMPLETED_STUDENTS_CSV.open(\"w\", newline=\"\", encoding=\"utf-8\") as f:
        writer = csv.writer(f)
        writer.writerow(
            [\"name\", \"identifier\", \"status_text\", \"progress_percent\", \"completed\"]
        )
        for s in students:
            writer.writerow(
                [
                    s.name,
                    s.identifier or \"\",
                    s.status_text,
                    s.progress_percent if s.progress_percent is not None else \"\",
                    s.completed,
                ]
            )

    serializable = []
    for s in students:
        d = asdict(s)
        d[\"completed\"] = s.completed
        serializable.append(d)

    with COMPLETED_STUDENTS_JSON.open(\"w\", encoding=\"utf-8\") as f:
        json.dump(serializable, f, ensure_ascii=False, indent=2)

