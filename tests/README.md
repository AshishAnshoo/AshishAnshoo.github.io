# Robot Framework tests for the website

These **13 end-to-end tests** open the website in a real Chromium browser (Robot Framework + Browser library / Playwright) and check it the way a visitor or recruiter would use it. GitHub Actions runs them on every change and every day, and **the site is only published if every check of the site itself passes**. (A broken *other* website, such as GitHub or LinkedIn being down, is reported but cannot block publishing.)

Latest results: **[test report](https://ashishanshoo.github.io/tests/report.html)** · [all CI runs](https://github.com/AshishAnshoo/AshishAnshoo.github.io/actions/workflows/site-tests.yml)

| File | What it is |
|---|---|
| [`portfolio.robot`](portfolio.robot) | **The 13 test cases**. Start here; they read almost like English. |
| [`resources/portfolio.resource`](resources/portfolio.resource) | Reusable keywords, locators and test data (like page objects) |
| [`libraries/LinkChecker.py`](libraries/LinkChecker.py) | Custom Python keyword library that checks links (with retries) |
| [`mutation_check.py`](mutation_check.py) | Breaks the site on purpose in 21 ways to prove each test really fails |
| [`requirements.txt`](requirements.txt) | Exact tool versions |

## What a test looks like

```robotframework
Call Button Reveals The Number On Hover
    Get Element States    ${CALL_NUMBER}    contains    hidden
    Hover    ${CALL_BUTTON}
    Get Element States    ${CALL_NUMBER}    contains    visible
    Get Text    ${CALL_NUMBER}    ==    +91 98158 87272
```

## What is tested

CV downloads (real PDFs, not error pages) · email/call/WhatsApp/LinkedIn links · phone number on hover · dark mode is remembered · menu links scroll to visible headings · images load and have alt text · no missing files · no broken outside links · link previews for LinkedIn/WhatsApp · phone layout · no JavaScript errors.

## Run them yourself

```bash
pip install -r tests/requirements.txt && rfbrowser init chromium
python3 -m http.server 8000 &                  # serve the site locally
robot -d results --variable BASE_URL:http://localhost:8000 tests/
python3 tests/mutation_check.py                # prove every test can fail
```

For the full explanation of the architecture and every test, see [`docs/HOW-IT-WORKS.md`](../docs/HOW-IT-WORKS.md).
