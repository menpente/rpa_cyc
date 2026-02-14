## Calamo y Cran browser automation

Python + Playwright automation that:

- Logs into Calamo y Cran with username/password.
- Scans the forum/activities page for threads older than a given age and reports them.
- Scans the student progress page and reports which students have completed the course.

The script only *reads* data and writes local CSV/JSON reports. It does not modify or delete anything on the site.

### Setup

1. Create and activate a virtual environment (optional but recommended):

```bash
cd automation
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
python -m playwright install
```

3. Configure credentials as environment variables:

```bash
export CALAMO_USERNAME="your_username"
export CALAMO_PASSWORD="your_password"
```

Optionally you can set:

- `OLD_THREAD_DAYS` – integer number of days to consider a thread "old" (default: 30).
- `CALAMO_LOGIN_URL` – explicit login URL if needed (default: base site URL).

### Running the automation

From the `automation` directory, run:

```bash
python -m main --task both
```

Options:

- `--task forum` – only scan forum threads and generate `old_threads_report.csv` / `.json`.
- `--task students` – only scan student completion and generate `completed_students.csv` / `.json`.
- `--task both` – run both scans (default).
- `--headed` – run the browser in visible (non-headless) mode.

Reports are written into the `reports` directory.

