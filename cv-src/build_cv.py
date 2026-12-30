#!/usr/bin/env python3
"""Builds the CV versions as HTML, then prints them to PDF with headless Brave.

Edit the content below, then run:  python3 cv-src/build_cv.py
Outputs (in the portfolio folder):
  Ashish_Sharma_CV.pdf            general version (manual + automation, SDET) — used on the website
  Ashish_Sharma_CV_Web3.pdf       Web3 / crypto-wallet version — used on the website
  Ashish_Sharma_CV_Manual_QA.pdf  manual-testing version, for Manual QA / Senior QA (Manual) roles —
                                  NOT linked on the website; send it directly when applying
"""
import html, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRAVE = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"

E = html.escape
REPO = "https://github.com/perawallet/"

CONTACT = (
    'Chandigarh, India · Remote or relocation · +91 98158 87272 · '
    '<a href="mailto:ashisharmanshoo.27@gmail.com">ashisharmanshoo.27@gmail.com</a> · '
    '<a href="https://www.linkedin.com/in/qaengineer-ashish-sharma">linkedin.com/in/qaengineer-ashish-sharma</a> · '
    'Portfolio: <a href="https://ashishanshoo.github.io">ashishanshoo.github.io</a>'
)
AVAIL = "Available immediately · no notice period"

VARIANTS = {
    "general": {
        "file": "Ashish_Sharma_CV",
        "doc_title": "Ashish Sharma — CV (Senior QA Engineer / SDET)",
        "title": "Senior QA Engineer (SDET) · Manual &amp; Automation Testing · Mobile, Web &amp; Web3",
        "summary": (
            "QA engineer and SDET with 6+ years testing mobile, web and API products, both hands-on and through "
            "automation. Before my current role I tested 7 products across two companies — from consumer and gaming "
            "apps to a crypto exchange, wallets and an NFT marketplace — and led a QA team of 4. Most recently I built "
            "a crypto wallet's entire end-to-end automation (iOS, Android and the browser extension) from scratch as "
            "the release gate in CI. ISTQB-certified; used to working remotely with European teams."
        ),
        "pera": [
            "<b>Built three test-automation repositories from scratch</b>: Android (294 cases), iOS (283) and the "
            "browser extension (60+), using Robot Framework, Appium and Playwright on BrowserStack real devices; "
            "also own the app's 240+ case cross-platform E2E suite.",
            "Made the suites the <b>release gate</b>: every staging build runs a smoke suite in Bitrise CI, and "
            "GitHub Actions checks block risky test code before it is merged.",
            "Covered the flows where money moves: onboarding and recovery, send/receive, swap, staking, "
            "WalletConnect, multisig, onramp, cloud backup, Ethereum multichain and the debit card.",
            "Diagnosed release-blocking crashes on Android and iOS from device logs and crash traces, verified "
            "fixes with A/B builds, and wrote a reusable script that unblocked iOS testing on BrowserStack.",
            "<b>Cut regression time</b>: moved from 1 to 5 parallel device sessions and removed screenshot "
            "overhead that took 37% of runtime; traced 43 CI failures to one root cause and fixed it everywhere.",
            "Worked in Agile release cycles with developers and product in a distributed European team.",
        ],
        "skills": [
            ("Manual testing", "Test planning, test case design, exploratory, functional, regression, smoke &amp; sanity, release validation, cross-device testing, defect reporting &amp; triage"),
            ("Automation", "Robot Framework, Appium (AppiumLibrary), Playwright (Browser library), Selenium WebDriver, pytest, Katalon Studio"),
            ("Devices &amp; cloud", "BrowserStack App Automate, iOS &amp; Android real devices, Xcode, TestFlight"),
            ("API &amp; performance", "Postman, Swagger / REST, JMeter (load, stress, performance)"),
            ("CI/CD &amp; tools", "Bitrise, GitHub Actions, Git/GitHub, Jira, Qase"),
            ("Languages", "Python (primary), Robot Framework, Bash; can read TypeScript / React Native code"),
            ("Domains", "Crypto wallets &amp; Web3, browser extensions, consumer &amp; gaming mobile apps, customer web portals"),
            ("Practices", "Test strategy, release gating, flaky-test triage, root-cause analysis, Agile/Scrum"),
        ],
    },
    "web3": {
        "file": "Ashish_Sharma_CV_Web3",
        "doc_title": "Ashish Sharma — CV (Senior QA / SDET, Web3 &amp; Crypto Wallets)",
        "title": "Senior QA Engineer (SDET) · Web3 &amp; Crypto Wallets · Mobile, Web &amp; Browser Extension",
        "summary": (
            "QA engineer and SDET with 4+ years in blockchain and crypto, inside 6+ years of software testing. I "
            "have tested 7 products across two companies, including a crypto exchange, wallets and an NFT marketplace, and most recently built the complete "
            "end-to-end automation for Pera Wallet — a non-custodial Algorand + Ethereum wallet — across iOS, "
            "Android and the browser extension, running as the release gate in CI. Strong on the flows where real "
            "funds move: send, swap, staking, multisig and dApp connections. ISTQB-certified; remote with European teams."
        ),
        "pera": [
            "<b>Built three test-automation repositories from scratch</b>: Android (294 cases), iOS (283) and the "
            "MV3 browser extension (60+), using Robot Framework, Appium and Playwright on BrowserStack real "
            "devices; also own the app's 240+ case cross-platform E2E suite.",
            "Automated the money paths end to end: onboarding and recovery-phrase import, send/receive, swap, "
            "staking, WalletConnect dApp sessions, multisig/shared accounts, onramp, cloud backup, Ethereum "
            "multichain (EVM) and the debit card.",
            "Made the suites the <b>release gate</b> in Bitrise CI, and added GitHub Actions checks — including an "
            "on-chain send-address guard so tests can only ever move testnet funds between known accounts.",
            "Diagnosed release-blocking crashes on Android and iOS from device logs and crash traces, verified "
            "fixes with A/B builds, and wrote a reusable script that unblocked iOS testing on BrowserStack.",
            "<b>Cut regression time</b>: moved from 1 to 5 parallel device sessions and removed screenshot "
            "overhead that took 37% of runtime; traced 43 CI failures to one root cause and fixed it everywhere.",
            "Worked in Agile release cycles with developers and product in a distributed European team.",
        ],
        "skills": [
            ("Web3 &amp; crypto", "Algorand, Ethereum/EVM, non-custodial wallets, WalletConnect, DeFi swaps, staking, multisig, onramp, testnet funding, browser-extension wallets (MV3)"),
            ("Automation", "Robot Framework, Appium (AppiumLibrary), Playwright (Browser library), Selenium WebDriver, pytest, Katalon Studio"),
            ("Manual testing", "Test planning, test case design, exploratory, functional, regression, release validation, defect reporting &amp; triage"),
            ("Devices &amp; cloud", "BrowserStack App Automate, iOS &amp; Android real devices, Xcode, TestFlight"),
            ("API &amp; performance", "Postman, Swagger / REST, JMeter (load, stress, performance)"),
            ("CI/CD &amp; tools", "Bitrise, GitHub Actions, Git/GitHub, Jira, Qase"),
            ("Languages", "Python (primary), Robot Framework, Bash; can read TypeScript / React Native code"),
        ],
    },
    "manual": {
        "file": "Ashish_Sharma_CV_Manual_QA",
        "doc_title": "Ashish Sharma — CV (Senior QA Engineer, Manual Testing)",
        "title": "Senior QA Engineer · Manual Testing · Mobile, Web &amp; API",
        "summary": (
            "Senior QA engineer with 6+ years of hands-on testing of mobile, web and API products: test planning, "
            "test case design, exploratory, functional, regression and release testing. I have tested 7 products "
            "across two companies — from consumer and gaming apps to a crypto exchange, wallets and an NFT "
            "marketplace — and led a QA team of 4. Most recently I was the QA engineer for Pera Wallet, a crypto "
            "wallet on iOS, Android and the browser, testing its releases and automating the regression suite with "
            "Robot Framework. ISTQB-certified; used to working remotely with European teams."
        ),
        "pera": [
            "Tested release candidates on iOS, Android and the browser extension, with the focus on the flows "
            "where real money moves: onboarding and account recovery, send/receive, swap, staking, WalletConnect, "
            "multisig, onramp, cloud backup and Ethereum multichain.",
            "<b>Designed 600+ test cases</b> across Android, iOS and the browser extension, covering happy paths, "
            "edge cases and negative scenarios for the critical user journeys.",
            "Found and reported <b>release-blocking bugs</b> with clear reproduction steps, device logs and crash "
            "traces, and verified the fixes on new builds before release.",
            "Wrote a manual QA guide for release testing, and tracked defects through to closure in Jira and Linear.",
            "Automated the regression suite with <b>Robot Framework</b> on real devices (BrowserStack), so every "
            "staging build is checked before release.",
            "Worked in Agile release cycles with developers and product in a distributed European team.",
        ],
        "antier": [
            "Tested Web3 products end to end — including a crypto exchange, crypto wallets and an NFT marketplace — "
            "on web, iOS and Android, as part of a QA team of 9+.",
            "Wrote test plans and test cases, and ran functional, regression and release testing.",
            "Logged and verified defects in Jira.",
            "API testing with Postman and Swagger; load, stress and performance testing with JMeter.",
        ],
        "skills": [
            ("Manual testing", "Test planning, test case design, test execution, exploratory, functional, regression, smoke &amp; sanity, release validation, cross-device testing"),
            ("Defect management", "Bug reports with clear steps, logs and evidence; triage and retesting; Jira, Linear, Qase"),
            ("Mobile &amp; web", "iOS &amp; Android real devices, BrowserStack, Xcode, TestFlight, browser extensions"),
            ("API &amp; performance", "Postman, Swagger / REST, JMeter (load, stress, performance)"),
            ("Automation", "Robot Framework (regression automation)"),
            ("Domains", "Crypto wallets &amp; Web3, browser extensions, consumer &amp; gaming mobile apps, customer web portals"),
            ("Practices", "Agile/Scrum, test strategy, release sign-off, root-cause analysis, mentoring testers"),
        ],
    },
}

ANTIER = [
    "Tested Web3 products end to end — including a crypto exchange, crypto wallets and an NFT marketplace — "
    "on web, iOS and Android, as part of a QA team of 9+.",
    "Manual testing: wrote test plans and test cases, ran functional, regression and release testing, and "
    "logged and verified defects in Jira.",
    "Automation: UI automation with Selenium WebDriver + Python/pytest and Katalon Studio, and mobile "
    "automation with Appium on BrowserStack.",
    "API and performance: API testing with Postman and Swagger; load, stress and performance testing with JMeter.",
]
INNOW8 = [
    "<b>Led a QA team of 4</b> testing iOS and Android consumer and gaming apps in Agile sprints.",
    "Wrote test cases and ran test cycles — exploratory, functional, regression and retesting — and tracked "
    "defects through to closure.",
    "Owned build validation through Xcode and TestFlight; trained and mentored new testers.",
]

CSS = """
@page { size: A4; margin: 13mm 15mm; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; color: #1a1a1a; font: 10.3pt/1.45 "Helvetica Neue", Helvetica, Arial, sans-serif; font-kerning: none; font-variant-ligatures: none; text-rendering: optimizeSpeed; }
a { color: #1d4ed8; text-decoration: none; }
h1, h2 { font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif; font-weight: 400; }
h1 { font-size: 23pt; margin: 0 0 2pt; line-height: 1.1; }
h2 { font-size: 13.5pt; margin: 13pt 0 5pt; padding-bottom: 2pt; border-bottom: 1px solid #e5e5e5; break-after: avoid; }
p { margin: 0 0 4pt; }
.title { font-weight: 650; font-size: 10.6pt; margin-bottom: 4pt; }
.contact { color: #333; }
.avail { font-weight: 600; }
.job { display: flex; justify-content: space-between; gap: 10pt; margin: 7pt 0 1pt; break-after: avoid; }
.job b { font-weight: 650; }
.when { color: #555; white-space: nowrap; }
.ctx { color: #555; margin-bottom: 2pt; }
ul { margin: 0 0 3pt; padding-left: 14pt; }
li { margin: 0 0 1.6pt; break-inside: avoid; }
.code { font-size: 9.3pt; color: #333; margin: 1pt 0 2pt; }
.skills { display: grid; grid-template-columns: 36mm 1fr; gap: 2pt 8pt; }
.skills dt { font-weight: 650; }
.skills dd { margin: 0; }
.keep { break-inside: avoid; }
"""

def bullets(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

def job(title, when, ctx=None):
    out = f'<div class="job"><span><b>{title}</b></span><span class="when">{when}</span></div>'
    if ctx:
        out += f'<p class="ctx">{ctx}</p>'
    return out

def render(v):
    skills = "".join(f"<dt>{k}</dt><dd>{val}</dd>" for k, val in v["skills"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{v['doc_title']}</title>
<meta name="robots" content="noindex"><style>{CSS}</style></head><body>
<h1>Ashish Sharma</h1>
<p class="title">{v['title']}</p>
<p class="contact">{CONTACT}</p>
<p class="avail">{AVAIL}</p>

<h2>Summary</h2>
<p>{v['summary']}</p>

<h2>Experience</h2>
{job('Software QA Automation Engineer — Pera Wallet, Algorand Foundation', 'May 2025 – Dec 2026 · Remote (contract)',
     'Non-custodial Algorand + Ethereum crypto wallet: React Native on iOS and Android, plus a browser extension')}
{bullets(v['pera'])}

<div class="keep">
{job('Senior Software Engineer – Test — Antier Solutions', 'Jul 2022 – Apr 2025 · Mohali', 'Blockchain and Web3 product development company')}
{bullets(v.get('antier', ANTIER))}
</div>
<div class="keep">
{job('Software QA Engineer (QA Lead) — Innow8 Apps', 'Aug 2021 – Mar 2022 · Mohali')}
{bullets(INNOW8)}
</div>
<div class="keep">
{job('Portal Support Engineer (Web &amp; Mobile Apps) — Pozitive Energy', 'Sep 2019 – Sep 2020 · Chandigarh / Ahmedabad')}
{bullets(['Supported and tested customer-facing web and mobile portals; reproduced, triaged and troubleshot production issues with engineering.'])}
</div>
<p class="ctx" style="margin-top:4pt">Earlier: software testing intern (Delhi, 2015) · intern, All India Radio, Prasar Bharati (Shimla, 2013)</p>

<div class="keep">
<h2>Skills</h2>
<dl class="skills">{skills}</dl>
</div>

<div class="keep">
<h2>Certifications &amp; education</h2>
<p>ISTQB Certified Tester – Foundation Level (CTFL), 2025 · Lean Six Sigma White Belt (CSSC), 2024</p>
<p><b>B.Tech, Electrical, Electronics &amp; Communication Engineering</b> — Sri Sukhmani Institute of Engineering &amp; Technology, Dera Bassi (Punjab Technical University) · First Division · 2019</p>
</div>
</body></html>
"""

if __name__ == "__main__":
    for key, v in VARIANTS.items():
        src = os.path.join(HERE, f"cv-{key}.html")
        with open(src, "w") as f:
            f.write(render(v))
        pdf = os.path.join(ROOT, v["file"] + ".pdf")
        subprocess.run([BRAVE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", "file://" + src],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print("built", pdf)
