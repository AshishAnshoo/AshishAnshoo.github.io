"""Mutation check: proves every test can actually fail.

For each mutation it copies the site to a temp folder, breaks ONE thing on purpose,
serves it, runs the ONE test that should catch it, and checks the result:
"FAIL" = the test caught the break (good); a mutation marked "PASS" is something the
tests must deliberately tolerate (e.g. GitHub's badge being down).
A test that still passes after its mutation is a false pass and must be fixed.

    python3 tests/mutation_check.py        # needs robotframework + robotframework-browser
"""
import re, shutil, subprocess, sys, tempfile, time, socket
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="mutation-"))
ROBOT = [sys.executable, "-m", "robot"]

def html_sub(old, new, count=1):
    def f(d):
        p = d / "index.html"; s = p.read_text()
        assert old in s, f"mutation anchor not found: {old[:60]}"
        p.write_text(s.replace(old, new, count))
    return f
def rm(name):      return lambda d: (d / name).unlink()
def overwrite(name, data): return lambda d: (d / name).write_bytes(data)
def truncate(name, n):     return lambda d: (d / name).write_bytes((d / name).read_bytes()[:n])

M = [
 ("control: nothing broken", None, None, "PASS"),
 ("role text changed", "Home Page Shows Name, Role And Photo", html_sub('<p class="role">Senior QA Engineer (SDET)', '<p class="role">Senior QA Engineer'), "FAIL"),
 ("profile photo missing", "Home Page Shows Name, Role And Photo", rm("photo.jpg"), "FAIL"),
 ("CV replaced by non-PDF", "General CV Downloads As A Real PDF", overwrite("Ashish_Sharma_CV.pdf", b"<html>" + b"x"*80000), "FAIL"),
 ("Web3 CV truncated", "Web3 CV Downloads As A Real PDF", truncate("Ashish_Sharma_CV_Web3.pdf", 1000), "FAIL"),
 ("hero WhatsApp wrong number", "Contact Buttons Point To The Right Person", html_sub('https://wa.me/919815887272', 'https://wa.me/919999999999'), "FAIL"),
 ("contact-section email wrong", "Contact Buttons Point To The Right Person", html_sub('<a class="btn primary" href="mailto:ashisharmanshoo.27@gmail.com">', '<a class="btn primary" href="mailto:someone@else.com">'), "FAIL"),
 ("contact-section LinkedIn wrong", "Contact Buttons Point To The Right Person", html_sub('<a class="btn" href="https://www.linkedin.com/in/qaengineer-ashish-sharma" target="_blank" rel="noopener">LinkedIn</a>\n      <a class="btn" href="tel:', '<a class="btn" href="https://www.linkedin.com/in/someone-else" target="_blank" rel="noopener">LinkedIn</a>\n      <a class="btn" href="tel:'), "FAIL"),
 ("number always visible", "Call Button Reveals The Number On Hover", html_sub('.btn.call .call-num { display: none; }', ''), "FAIL"),
 ("theme not saved", "Theme Toggle Switches And Remembers The Choice", html_sub("localStorage.setItem('theme', root.dataset.theme);", ''), "FAIL"),
 ("section id renamed", "Menu Links Scroll To Their Sections", html_sub('<section id="skills"', '<section id="skillz"'), "FAIL"),
 ("menu bar covers headings", "Menu Links Scroll To Their Sections", html_sub('section[id] { scroll-margin-top: 80px; }', ''), "FAIL"),
 ("GitHub badge down (must NOT fail)", "Every Image Loads And Has A Description", html_sub('actions/workflows/site-tests.yml/badge.svg', 'actions/workflows/nope.yml/badge.svg'), "PASS"),
 ("image alt removed", "Every Image Loads And Has A Description", html_sub('alt="Ashish on a balcony with snow peaks and prayer flags behind"', ''), "FAIL"),
 ("gallery image missing", "Every Image Loads And Has A Description", rm("img/spiti.jpg"), "FAIL"),
 ("preview image missing", "Site Files Are All Reachable", rm("og-image-v3.png"), "FAIL"),
 ("dead GitHub link", "External Links Are Not Broken", html_sub('tree/main/site-src', 'tree/main/does-not-exist'), "FAIL"),
 ("og:title removed", "Link Preview Is Set Up For LinkedIn And WhatsApp", lambda d: (d/"index.html").write_text(re.sub(r'<meta property="og:title"[^>]*>', '', (d/"index.html").read_text())), "FAIL"),
 ("page too wide on phone", "Phone Layout Has No Sideways Scroll And Photo Sits Above Name", html_sub('<main id="top">', '<main id="top"><div style="width:1500px;height:1px"></div>'), "FAIL"),
 ("uncaught JS exception", "Page Has No JavaScript Errors", html_sub('</body>', '<script>window.notDefinedFn()</script></body>'), "FAIL"),
 ("stylesheet 404", "Page Has No JavaScript Errors", html_sub('</head>', '<link rel="stylesheet" href="missing.css"></head>'), "FAIL"),
 ("console.error", "Page Has No JavaScript Errors", html_sub('</body>', "<script>console.error('boom')</script></body>"), "FAIL"),
]

def wait_until_serving(port, timeout=15):
    """Poll the local server until it answers (no blind sleep)."""
    import urllib.request
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(f"http://localhost:{port}/", timeout=1).close()
            return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError(f"local server on port {port} did not start")

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

ok = True
print(f"Working in {WORK}")
for i, (name, test, mutate, expect) in enumerate(M):
    d = WORK / f"m{i:02d}"
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(REPO, d, ignore=shutil.ignore_patterns(".git", "tests", ".github", "site-src", "cv-src"))
    if mutate: mutate(d)
    port = free_port()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port)], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wait_until_serving(port)
    cmd = ROBOT + ["-d", str(d / "_out"), "--variable", f"BASE_URL:http://localhost:{port}", "--console", "none"]
    cmd += ["--test", test] if test else ["--exclude", "external"]
    rc = subprocess.run(cmd + [str(REPO / "tests")]).returncode
    srv.terminate(); srv.wait()
    got = "PASS" if rc == 0 else "FAIL"
    verdict = "OK " if got == expect else "BAD"
    ok &= got == expect
    print(f"{verdict} {name:32} expected {expect}, got {got}   [{test or 'all non-external tests'}]", flush=True)
print("ALL MUTATIONS BEHAVED AS EXPECTED" if ok else "SOME MUTATIONS SURVIVED")
sys.exit(0 if ok else 1)
