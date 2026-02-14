from datetime import timedelta
from pathlib import Path
import os

# Base URLs
BASE_URL = "https://online.calamoycran.com"

# Target pages
FORUM_URL = (
    "https://online.calamoycran.com/general/prt/prg/mnt/forosyactividades.php"
    "?codcurso=C28395"
)

STUDENTS_URL = (
    "https://online.calamoycran.com/general/prt/prg/mnt/alu_lecc.php"
    "?codcurso=C28395&varp=193"
)

# Login page URL (may redirect when accessing a protected page)
LOGIN_URL = os.getenv("CALAMO_LOGIN_URL", BASE_URL)

# Age threshold for \"old\" threads
OLD_THREAD_AGE = timedelta(days=int(os.getenv("OLD_THREAD_DAYS", "30")))

# Output paths
PROJECT_ROOT = Path(__file__).resolve().parent
REPORTS_DIR = PROJECT_ROOT / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

OLD_THREADS_CSV = REPORTS_DIR / "old_threads_report.csv"
OLD_THREADS_JSON = REPORTS_DIR / "old_threads_report.json"

COMPLETED_STUDENTS_CSV = REPORTS_DIR / "completed_students.csv"
COMPLETED_STUDENTS_JSON = REPORTS_DIR / "completed_students.json"


def get_credentials() -> tuple[str, str]:
    \"\"\"Read username/password from environment variables.

    Expected:
      CALAMO_USERNAME
      CALAMO_PASSWORD
    \"\"\"

    username = os.getenv("CALAMO_USERNAME")
    password = os.getenv("CALAMO_PASSWORD")
    if not username or not password:
        raise RuntimeError(
            "Missing credentials. Set CALAMO_USERNAME and CALAMO_PASSWORD environment variables."
        )
    return username, password

