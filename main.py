import argparse

from playwright.sync_api import sync_playwright

from .auth import login
from .forum_scan import scan_forum, export_old_threads
from .students_scan import scan_students, export_completed_students


def run(task: str, headless: bool = True) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            if task in ("forum", "both"):
                old_threads = scan_forum(page)
                print(f"Found {len(old_threads)} old threads.")
                export_old_threads(old_threads)

            if task in ("students", "both"):
                students = scan_students(page)
                completed = [s for s in students if s.completed]
                print(f"Found {len(completed)} completed students.")
                export_completed_students(completed)
        finally:
            context.close()
            browser.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calamo y Cran automation: forum cleanup & student completion reports."
    )
    parser.add_argument(
        "--task",
        choices=["forum", "students", "both"],
        default="both",
        help="Which task to run.",
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run browser in headed (non-headless) mode.",
    )

    args = parser.parse_args()
    run(task=args.task, headless=not args.headed)


if __name__ == "__main__":
    main()

