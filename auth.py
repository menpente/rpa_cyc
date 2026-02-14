from playwright.sync_api import Page

from .config import LOGIN_URL, get_credentials


def login(page: Page) -> None:
    \"\"\"Log into Calamo y Cran using username/password.

    This implementation assumes that visiting LOGIN_URL shows a login form
    with username, password and submit elements. If the real login page
    is different, adjust the selectors accordingly.
    \"\"\"

    username, password = get_credentials()

    # Go to login page (or a protected URL that redirects to login)
    page.goto(LOGIN_URL, wait_until=\"load\")

    # TODO: adjust selectors to match the actual login form
    user_selector = \"input[name='usuario'], input[name='username']\"
    pass_selector = \"input[type='password']\"
    submit_selector = \"button[type='submit'], input[type='submit']\"

    # Fill form
    page.fill(user_selector, username)
    page.fill(pass_selector, password)

    # Submit and wait for navigation
    with page.expect_navigation():
        page.click(submit_selector)

    # Optional sanity check: make sure we're no longer on the login page
    if \"login\" in page.url.lower():
        raise RuntimeError(\"Login seems to have failed; still on login page.\")

