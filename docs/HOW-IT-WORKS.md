# How this portfolio works

This website is small, but it is built like a real product. **Python generates the page, Robot Framework tests it, and GitHub Actions publishes it only if every check of the site itself passes.** This document explains every piece: what it does, how it works, and why it was built that way.

**Contents**
1. [The 30-second version](#1-the-30-second-version)
2. [The big picture](#2-the-big-picture)
3. [What is in the repository](#3-what-is-in-the-repository)
4. [Part A: the Python site generator](#4-part-a-the-python-site-generator)
5. [Part B: the Robot Framework test suite](#5-part-b-the-robot-framework-test-suite)
6. [Part C: CI/CD with GitHub Actions](#6-part-c-cicd-with-github-actions)
7. [How we know the tests work: mutation testing](#7-how-we-know-the-tests-work-mutation-testing)
8. [Real bugs found while building this](#8-real-bugs-found-while-building-this)
9. [Design decisions and trade-offs](#9-design-decisions-and-trade-offs)
10. [Everyday tasks](#10-everyday-tasks)
11. [Glossary](#11-glossary)

---

## 1. The 30-second version

> "My portfolio is a static website on GitHub Pages. The text lives in a YAML file. A Python script uses a Jinja2 template to turn it into the HTML page. A Robot Framework suite using the Browser library (Playwright) runs 13 end-to-end tests on it: CV downloads, contact links, dark mode, phone layout, broken links, JavaScript errors and more. A custom Python library checks the links. GitHub Actions runs everything on every push and once a day. The site is published only if every check of the site itself passes. Then, once the live site serves the new version, the tests run again against it to prove the deploy worked. To prove the tests themselves are trustworthy, I mutation-test them: I break the site on purpose in 21 different ways and check that the right test fails each time."

---

## 2. The big picture

```mermaid
flowchart LR
    A["You edit<br/>content.yaml"] --> B["python3 site-src/build.py<br/>(writes index.html)"]
    B --> C["git push"]
    C --> D{{"GitHub Actions"}}
    E["Every day 09:00 IST"] --> D
    D --> T["Job 1: test<br/>build check + 13 Robot tests<br/>on a local copy"]
    T -- "all own-site checks passed" --> P["Job 2: deploy<br/>publish to GitHub Pages"]
    T -- "any failed" --> X["Nothing is published.<br/>The old site stays live.<br/>GitHub emails you."]
    P --> V["Job 3: verify-live<br/>waits for the new version,<br/>then 12 tests against<br/>ashishanshoo.github.io"]
```

Three ideas carry the whole design:

| Idea | What it means here |
|---|---|
| **Single source of truth** | All text lives in one place (`content.yaml`). The HTML is *generated*, never hand-edited. |
| **Quality gate** | The tests decide whether the site is published. A broken version can never replace a working one. |
| **Verify, don't assume** | After publishing, the tests run again on the real website. The tests themselves are checked by mutation testing. |

---

## 3. What is in the repository

```
AshishAnshoo.github.io/
├── index.html                      ← the page visitors see (GENERATED, don't edit by hand)
├── photo.jpg, img/, og-image-v3.png← images
├── Ashish_Sharma_CV*.pdf           ← the two CVs
│
├── site-src/                       ← PART A: the Python generator
│   ├── content.yaml                ←   all the words on the site
│   ├── build.py                    ←   the build script
│   └── templates/
│       ├── index.html.j2           ←   page layout with placeholders (Jinja2)
│       └── style.css               ←   the design
│
├── tests/                          ← PART B: the Robot Framework suite
│   ├── portfolio.robot             ←   the 13 test cases
│   ├── resources/portfolio.resource←   reusable keywords + locators + variables
│   ├── libraries/LinkChecker.py    ←   custom Python keyword library
│   ├── mutation_check.py           ←   proves every test can fail (section 7)
│   └── requirements.txt            ←   exact tool versions
│
├── .github/                        ← PART C: CI/CD
│   ├── workflows/site-tests.yml    ←   the pipeline: test → deploy → verify-live
│   └── actions/setup-robot/        ←   shared "install everything" step
│
├── cv-src/                         ← sources for the CV PDFs (separate tool)
└── docs/HOW-IT-WORKS.md            ← this document
```

Only the website files are published. The pipeline copies everything except `tests/`, `site-src/`, `docs/`, `cv-src/`, the README and hidden files, then adds the latest test report under `/tests/`.

---

## 4. Part A: the Python site generator

### The problem it solves
A browser can only display HTML. Writing HTML by hand mixes **content** (your jobs, skills, phone number) with **markup** (`<div class="card">…`). Changing one job means editing HTML carefully without breaking it. The generator separates them:

| File | Contains | Who edits it |
|---|---|---|
| `content.yaml` | **What** the site says | You, whenever something changes |
| `templates/index.html.j2` | **How** it is laid out | Rarely, for a layout change |
| `templates/style.css` | **How** it looks | Rarely, for a design change |
| `build.py` | **The glue**: joins the three into `index.html` | Almost never |

### YAML in one minute
YAML is a human-friendly data format. Indentation shows structure, `- ` starts a list item, and `key: value` is a field:

```yaml
experience:
  jobs:
    - title: Senior Software Engineer – Test
      company: Antier Solutions
      when: Jul 2022 – Apr 2025 · Mohali
      points:
        - Tested Web3 products end to end ...
```

Gotcha (we hit it): inside `{ }` a comma separates fields. So `{ n: "630+", l: across Android, iOS and ... }` silently cuts the text at the comma. **Quote any text that contains a comma or a colon.** The build now detects this and stops (see the safety checks below).

### Jinja2 in one minute
Jinja2 is a templating engine: HTML with placeholders that Python fills in.

| Syntax | Meaning | Example from our template |
|---|---|---|
| `{{ ... }}` | print a value | `<h1>{{ person.name }}</h1>` |
| `{% for %}` | repeat for each item | `{% for job in experience.jobs %} … {% endfor %}` |
| `{% if %}` | show only if | `{% if job.get('context') %}<div class="ctx">…{% endif %}` |
| `\|filter` | transform a value | `{{ c.phone \| digits }}` turns `+91 98158 87272` into `919815887272` |
| `{% macro %}` | a reusable piece, like a function | `card(item)` draws one highlight card, used 9 times |

Note how the phone number is written **once** in YAML, yet produces the `tel:` link, the WhatsApp link, the hover text and the contact button. One edit updates all four. That is the "single source of truth" idea.

### What `build.py` does, step by step
1. **Load** `content.yaml` with `yaml.safe_load` (the safe loader never runs code hidden in a file).
2. **Validate** it: every required section must exist, and no value may be empty.
3. **Count the tests** in `tests/*.robot`, so the "13 end-to-end checks" text on the site can never go stale.
4. **Render** the template with Jinja2 and inline the CSS.
5. **Write** `index.html`, or in `--check` mode compare it with the committed file instead.

### The safety checks (why the generator can't silently produce a broken page)

| Check | Protects against | How |
|---|---|---|
| `autoescape=True` | Text like `Manual & Automation` or `<` breaking the HTML | Jinja2 converts `&` to `&amp;` automatically |
| `rich` filter | Needing HTML for bold text | Escapes first, *then* turns `**bold**` into `<b>bold</b>`. Only bold is allowed. |
| `StrictUndefined` | A typo like `{{ person.nmae }}` printing nothing | The build stops with an error naming the bad field |
| Empty-value check | The YAML comma mistake blanking part of a sentence | The build stops and names the field: `content.stats[2]...` |
| `--check` mode (in CI) | Editing YAML but forgetting to rebuild | CI rebuilds in memory, compares with `index.html`, fails and shows a diff |

---

## 5. Part B: the Robot Framework test suite

### Robot Framework basics
Robot Framework (RF) is a keyword-driven test framework written in Python. Tests read almost like English, and every line is a **keyword** followed by its arguments, separated by 4+ spaces:

```robotframework
Call Button Reveals The Number On Hover
    [Tags]    contact
    Get Element States    ${CALL_NUMBER}    contains    hidden
    Hover    ${CALL_BUTTON}
    Get Element States    ${CALL_NUMBER}    contains    visible
    Get Text    ${CALL_NUMBER}    ==    +91 98158 87272
```

A suite is organised in sections:

| Section | Purpose | Where |
|---|---|---|
| `*** Settings ***` | Libraries, resources, setup and teardown | top of each file |
| `*** Variables ***` | Test data and locators (`${EMAIL}`, `${CALL_BUTTON}`) | `portfolio.resource` |
| `*** Keywords ***` | Your own reusable steps built from other keywords | `portfolio.resource` |
| `*** Test Cases ***` | The tests themselves | `portfolio.robot` |

This follows the usual layering: **test cases** say *what* is checked, **resource keywords** say *how*, and **libraries** do the low-level work. If the page structure changes, you update one locator in the resource file and no test needs to change, much like a page-object model.

### The Browser library (Playwright)
`robotframework-browser` drives a real Chromium browser using **Playwright**, Microsoft's modern browser-automation engine. Compared with the older SeleniumLibrary, it:

- **auto-waits**: `Click` waits until the element is visible, stable and enabled, so there are no `Sleep` calls and far less flakiness.
- **has assertions built in**: `Get Text    ${X}    contains    SDET` reads *and* checks in one step, and retries until the timeout (10s here).
- **uses isolated contexts**: Playwright has three levels, **Browser → Context → Page**. A context is a fresh, incognito-like profile. Every test calls `Open Portfolio`, which creates a new context, so tests can't leak state (dark-mode choice, localStorage) into each other.
- **can do what Selenium can't easily**: emulate dark mode (`Emulate Media`), catch downloads (`Promise To Wait For Download`), and read console logs and page errors.

### The 13 tests: what, how, and which bug each catches

| # | Test | How it checks | Bug it catches |
|---|---|---|---|
| 1 | Home Page Shows Name, Role And Photo | Title, role text, availability pill; JS checks that the photo actually decoded (`naturalWidth > 0`) | Wrong heading, missing photo |
| 2 | General CV Downloads As A Real PDF | Clicks the button and catches the download: right file name, size > 50 KB, first bytes are `%PDF-` | Missing CV, or an HTML error page served as "CV.pdf" |
| 3 | Web3 CV Downloads As A Real PDF | Same for the second CV | Truncated or corrupt PDF |
| 4 | Contact Buttons Point To The Right Person | Exact `mailto:`, `tel:`, `wa.me` and LinkedIn links, in the hero AND the Contact section | A typo in the phone number or email |
| 5 | Call Button Reveals The Number On Hover | Number hidden → hover → visible with the exact text | Broken hover CSS |
| 6 | Theme Toggle Switches And Remembers The Choice | Forces light mode, clicks the toggle → dark, reloads → still dark | Dark mode not saved |
| 7 | Menu Links Scroll To Their Sections | Clicks each menu link, **waits until scrolling stops**, checks the section label sits below the sticky menu bar | Headings hidden under the menu bar |
| 8 | Every Image Loads And Has A Description | Forces lazy images to load; own images must decode, every image needs alt text | Broken images, accessibility gaps |
| 9 | Site Files Are All Reachable | HTTP check of every same-site image, PDF and the link-preview image | A deleted or renamed file |
| 10 | External Links Are Not Broken | HTTP check of every outside link, using the custom Python library | Dead GitHub or LinkedIn links |
| 11 | Link Preview Is Set Up For LinkedIn And WhatsApp | `og:title`, `og:description`, `og:image`, meta description | Ugly or empty link previews when shared |
| 12 | Phone Layout Has No Sideways Scroll And Photo Sits Above Name | 390×844 phone screen: page width = screen width, photo above name, buttons visible | Mobile layout breaking |
| 13 | Page Has No JavaScript Errors | Failed file loads (status ≥ 400), uncaught exceptions (`Get Page Errors`) and `console.error` messages | Broken scripts and missing files |

**Tags** group the tests: `smoke` (core checks), `cv`, `contact`, `ui`, `a11y`, `links`, `external`, `seo`, `mobile`. Run a group with `--include smoke`.

### The custom Python library: `LinkChecker.py`
Why a custom library? JavaScript in a browser **cannot read the status code of another website** (the browser's CORS security rule hides it). Python has no such limit, so the link check runs in Python.

How RF uses it: the resource file says `Library    ../libraries/LinkChecker.py`. Any method marked `@keyword("Link Should Be Reachable")` becomes a keyword the tests can call, like the built-in ones.

What it does for each URL:
1. Sends a **HEAD** request (only headers, no page body: fast). If the server refuses HEAD (403/405/501), it falls back to **GET**.
2. **2xx/3xx** = OK. **404** and other hard errors = broken, reported at once with no retry.
3. **Transient** problems (network error, timeout, 429 "too many requests", 5xx) are **retried up to 2 more times**, waiting 3s and then 6s. One slow response can't fail the run.
4. LinkedIn answers bots with a non-standard **999**. That is logged as a warning, not a failure, because the link works for real visitors.
5. `All Links Should Be Reachable` checks **every** link and lists *all* broken ones in one failure message, not just the first.

---

## 6. Part C: CI/CD with GitHub Actions

### GitHub Actions in one minute

| Term | Meaning |
|---|---|
| **Workflow** | An automation file in `.github/workflows/`. Ours is `site-tests.yml`. |
| **Trigger** (`on:`) | What starts it: a `push` to main, a `schedule` (daily cron), or `workflow_dispatch` (a manual button) |
| **Runner** | A fresh, free Linux machine from GitHub that exists only for the run |
| **Job** | A group of steps on one runner. Jobs can depend on each other (`needs:`). |
| **Step / Action** | One command, or a reusable published step such as `actions/checkout@v4` |
| **Composite action** | Our own reusable step: `.github/actions/setup-robot` installs everything, shared by two jobs |
| **Artifact** | Files kept after the run, such as the Robot report (downloadable from the run page) |

### The three jobs

**Job 1: `test`** (the gate)
1. Check out the commit and install Python 3.12, Node 20, the pinned Robot Framework 7.3.2, Browser 19.9.0, Jinja2, PyYAML and Chromium.
2. `build.py --check`: is `index.html` in sync with `content.yaml`?
3. Start a local web server (`python -m http.server 8000`) and **wait until it really answers** (no blind `sleep`).
4. Run all Robot tests against `http://localhost:8000`.
5. Always save the report as an artifact, even on failure, so you can see why it failed.
6. Assemble the website folder (`_site`), add the report under `/tests/`, and confirm that both `index.html` and the report exist.

**Job 2: `deploy`** (runs only if job 1 passed, and only from `main`)
Publishes `_site` to GitHub Pages. Only this job holds the `pages: write` permission. The test job, which runs downloaded code and visits outside websites, can only read the repo (**least privilege**).

**Job 3: `verify-live`** (runs after deploy)
Runs the tests again against the real **https://ashishanshoo.github.io** (all 12 that don't depend on other websites). This proves the deploy actually worked: the right files are online and nothing is a 404.

There is a trap here. GitHub's CDN may keep serving the **previous** version for up to 10 minutes (`cache-control: max-age=600`). Testing too early would test the old page, which passes, so the job would go green without checking the new version at all. To avoid that, the test job records a **fingerprint** (SHA-256 hash) of the exact `index.html` it published. verify-live downloads the live page every 10 seconds and starts testing only when its fingerprint matches (giving up after 15 minutes).

### Why test a local copy first, then the live site?
- Testing **before** publishing means a broken version never goes live. The local copy is exactly what is about to be published.
- Testing **after** publishing catches problems in the publishing step itself.

### External links: skip on push, fail daily
Other websites are outside your control. If GitHub had a hiccup while you fixed a typo, your fix shouldn't be blocked. So:

| Run | A broken *external* link | A broken *own* file or feature |
|---|---|---|
| On push or manual run | Reported as **SKIP** (`--skiponfailure external`); the site still publishes | **FAIL**, nothing is published |
| Daily 09:00 IST | **FAIL**, and GitHub emails you | **FAIL** |

This is how the 3 private Pera repositories were caught: their links started returning 404.

### Other reliability choices
- **Pinned versions**: Robot Framework, the Browser library, Jinja2 and PyYAML have exact versions in `requirements.txt`, and the runner is pinned to `ubuntu-24.04`. Node (22 LTS) and the GitHub actions (`@v7` etc.) are pinned to a *major* version, so they get security fixes but no breaking changes. A few of the Browser library's own dependencies follow version ranges. We pinned Ubuntu after `ubuntu-latest` moved to 26.04, which Playwright's Chromium doesn't support yet.
- **`concurrency: pages`**: two runs never publish at the same time. A newer run waits; it doesn't cancel a deploy halfway.
- **Report published with the site**: https://ashishanshoo.github.io/tests/report.html shows the report of the run that produced the version you're looking at. A failed run publishes nothing (that's the point), so its report is under the run in the **Actions** tab instead.
- **Public badge = push runs** (`badge.svg?event=push`): the badge on the site shows whether your latest *change* passed. A daily run that fails because another website is briefly down emails you but doesn't turn your public badge red.
- **Known GitHub limit**: on a repository with no commits for 60 days, GitHub pauses scheduled (daily) runs. It emails a warning first, and any push (or re-enabling the workflow in the **Actions** tab) turns them back on.

---

## 7. How we know the tests work: mutation testing

A test that can never fail is worse than no test, because it gives false confidence. **Mutation testing** checks the tests themselves: break the site on purpose in one specific way, run the one test that should notice, and confirm that it fails.

`tests/mutation_check.py` automates this. For each mutation it copies the site to a temporary folder, applies one break, serves it, runs the matching test, and compares the result with what's expected:

| Mutation (what we broke) | Test that must catch it | Expected |
|---|---|---|
| *(nothing: control run)* | all 12 non-external tests | PASS |
| Role text changed | Home Page | FAIL ✅ |
| Profile photo deleted | Home Page | FAIL ✅ |
| CV replaced by an HTML file | General CV | FAIL ✅ |
| Web3 CV cut to 1 KB | Web3 CV | FAIL ✅ |
| WhatsApp number changed | Contact Buttons | FAIL ✅ |
| Contact-section email changed | Contact Buttons | FAIL ✅ |
| Contact-section LinkedIn changed | Contact Buttons | FAIL ✅ |
| Phone number always visible | Call Button Hover | FAIL ✅ |
| Theme choice not saved | Theme Toggle | FAIL ✅ |
| Section id renamed | Menu Links | FAIL ✅ |
| Menu bar covering headings | Menu Links | FAIL ✅ |
| GitHub's badge image down | Images | **PASS** ✅ (must *not* block a deploy) |
| Image alt text removed | Images | FAIL ✅ |
| Gallery image deleted | Images | FAIL ✅ |
| Link-preview image deleted | Site Files | FAIL ✅ |
| GitHub link pointed at a missing page | External Links | FAIL ✅ |
| `og:title` removed | Link Preview | FAIL ✅ |
| Page made wider than a phone | Phone Layout | FAIL ✅ |
| A script that crashes | JavaScript Errors | FAIL ✅ |
| A stylesheet that 404s | JavaScript Errors | FAIL ✅ |
| A `console.error` | JavaScript Errors | FAIL ✅ |

Result: **22 of 22 behave as expected** (1 control run + 21 mutations), and the clean suite passed 5 runs in a row (no flakiness). Mutation testing found two real false passes along the way (section 8).

---

## 8. Real bugs found while building this

These make good interview stories, because each one is a real lesson in test design. Several were found by mutation testing or by independent code review, not by the tests passing.

1. **Dead links on the live site.** The first test run found that the 3 Pera Wallet test repositories had been made private, so every visitor clicking them got a 404. *Fix:* those cards now say "private · walkthrough on request", and a public card points to this suite. *Lesson:* external links rot silently, so check them on a schedule.

2. **Section headings hidden under the menu bar.** The independent review spotted it and a measurement confirmed it: after clicking "Skills", the heading sat at 0px, under the 57px sticky menu. *Fix:* CSS `scroll-margin-top: 80px`. *Lesson:* "the element is on screen" is not the same as "the user can see it".

3. **A test that passed by luck (smooth scrolling).** Even with the stricter check, mutation testing showed the menu test still passed with the bug put back. Smooth scrolling animates *through* the valid zone, and the retry loop checked at exactly that moment. *Fix:* wait until the scroll position is still for 10 frames, then check once. *Lesson:* retrying an assertion on something that is still moving can turn a bug into a pass.

4. **JavaScript crashes not detected.** The "no JavaScript errors" test only read console messages, but an uncaught exception is a separate event in Playwright. *Fix:* also check `Get Page Errors`. *Lesson:* know exactly what your tool collects. This was found independently by mutation testing and by the code review.

5. **YAML silently cut a sentence.** An unquoted comma inside `{ }` turned "across Android, iOS and the browser extension" into "across Android". *Fix:* quoted it, and the build now refuses empty values. *Lesson:* make silent failures loud.

6. **CI broke when GitHub updated its machines.** `ubuntu-latest` became Ubuntu 26.04, which Playwright's Chromium doesn't support. *Fix:* pinned `ubuntu-24.04`. *Lesson:* "latest" is a moving target, so pin your environments.

7. **The post-deploy check could pass without checking anything new.** A senior review spotted that verify-live tested the live site right after deploying. GitHub's CDN can serve the *previous* version for up to 10 minutes, so the tests could pass against the old page. *Fix:* fingerprint the published page and wait until the live site serves that exact fingerprint before testing. *Lesson:* a green check only means something if you know *what* it checked.

---

## 9. Design decisions and trade-offs

**Why a static site and not Flask or Django?**
A one-page portfolio has no database, logins or forms. A static page is the fastest, safest and free option (GitHub Pages). Flask or Django would need a server running 24/7. Python is used where it adds value: generating the page and testing it.

**Why Robot Framework with the Browser library and not Selenium?**
Playwright auto-waits, which means less flakiness. It also has built-in assertions, isolated contexts, download handling, media emulation and access to console logs and page errors. Robot Framework keeps the tests readable for non-programmers.

**Why test before deploy *and* after?**
Before: a broken version never goes live. After: it proves the publish step really worked, and it waits for the new version first, so it can't pass by testing the old one.

**Why can external links not block a push?**
You can't control other websites. Your own change shouldn't wait for GitHub or LinkedIn to recover. The daily run still fails loudly, so nothing goes unnoticed.

**Why mutation testing?**
Green tests only mean something if they can turn red. Mutation testing found two false passes that normal runs would never have shown.

**What it does not cover (honest limits, and next steps)**
- Only **Chromium**. Firefox and WebKit could be added with one line each (Playwright supports both).
- No **visual regression** (screenshot comparison). It could be added with Browser's `Take Screenshot` plus an image diff.
- Accessibility is checked only for alt text. A full audit (axe-core or Lighthouse) would be the next step.
- No performance budget (page weight or load time).

---

## 10. Everyday tasks

**Change some text (a job, a skill, the availability date)**
```bash
# 1. edit site-src/content.yaml
python3 site-src/build.py        # 2. regenerate index.html
git add -A && git commit -m "Update ..." && git push   # 3. CI tests and publishes it
```

**Run the tests on your Mac**
On this Mac, `python3.9` is the Python that has Robot Framework 7.3.2 and the Browser library (plain `python3` has an older Robot Framework 6.1 and no Browser library).
```bash
cd ~/Documents/portfolio
python3 -m http.server 8765 &                       # serve the site locally
python3.9 -m robot -d /tmp/results --variable BASE_URL:http://localhost:8765 tests/
open /tmp/results/report.html
python3.9 -m robot --include smoke -d /tmp/results --variable BASE_URL:http://localhost:8765 tests/   # smoke only
python3.9 -m robot -d /tmp/live --exclude external --variable BASE_URL:https://ashishanshoo.github.io tests/  # test the LIVE site
```

**Prove the tests still catch bugs**: `python3.9 tests/mutation_check.py` (takes about 3 minutes)

**Add a new test**: add a test case to `tests/portfolio.robot` (put new locators and keywords in the resource file). The count on the website updates automatically on the next build. Add a matching mutation to `mutation_check.py` to prove the new test can fail.

**When a run fails**: open the run under the repo's **Actions** tab. The failed job turns red. Download the `robot-report` artifact and open `log.html`, which shows every keyword, every value and a screenshot at the failure. The live site is unaffected, because nothing was published.

---

## 11. Glossary

| Term | Meaning |
|---|---|
| **Static site** | Plain files (HTML, CSS, images) served as they are, with no server-side code |
| **GitHub Pages** | GitHub's free hosting for static sites |
| **YAML** | Human-readable data format (indentation = structure) |
| **Jinja2** | Python templating engine: HTML with `{{ placeholders }}` |
| **Robot Framework** | Python-based, keyword-driven test automation framework |
| **Browser library** | Robot Framework library that drives browsers through Playwright |
| **Playwright** | Microsoft's browser-automation engine (Chromium, Firefox, WebKit) |
| **Keyword** | One reusable step in Robot Framework, built-in or your own |
| **Resource file** | A shared file of keywords and variables (`.resource`) |
| **Locator** | How a test finds an element, for example `css=header.hero h1` |
| **Context** | An isolated browser profile; each test gets a fresh one |
| **CI/CD** | Continuous Integration / Continuous Delivery: automatically test and publish every change |
| **Quality gate** | An automatic check that must pass before something is released |
| **Least privilege** | Give each job only the permissions it needs |
| **CDN** | The network of servers that delivers the site worldwide (and may cache old versions briefly) |
| **Mutation testing** | Breaking the product on purpose to prove the tests notice |
| **False pass** | A test that passes even though the thing it checks is broken |
| **Flaky test** | A test that sometimes passes and sometimes fails with no change |
| **CORS** | Browser security rule that hides other websites' responses from page scripts |
| **HEAD request** | Asks a server for headers only: a quick "does this exist?" |
