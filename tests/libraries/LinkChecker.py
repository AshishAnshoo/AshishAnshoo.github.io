"""Robot Framework library: checks that links on the portfolio are reachable.

Browser-side fetch() cannot read cross-origin status codes, so external links are
checked from Python instead.
"""
import time
import urllib.error
import urllib.request

from robot.api import logger
from robot.api.deco import keyword, library

# Sites that block automated clients with a non-standard status but work in a real browser.
BOT_BLOCKED = {"linkedin.com": {999}}

USER_AGENT = "Mozilla/5.0 (portfolio link check; +https://ashishanshoo.github.io)"

# Answers that usually mean "try again later", not "this link is dead".
TRANSIENT = {429, 500, 502, 503, 504}
ATTEMPTS = 3          # first try + 2 retries
BACKOFF_SECONDS = 3   # wait 3s, then 6s


@library(scope="GLOBAL")
class LinkChecker:

    def _status_once(self, url, timeout):
        """One check: HEAD first (cheap), GET if the server refuses HEAD."""
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    return resp.status
            except urllib.error.HTTPError as err:
                if method == "HEAD" and err.code in (403, 405, 501):
                    continue  # some servers refuse HEAD; retry with GET
                return err.code
            except Exception as err:  # DNS, TLS, timeout
                return f"error: {err.__class__.__name__}: {err}"
        return "error: no response"

    def _status(self, url, timeout):
        """Retries network errors and 'try later' answers; a real 404 is returned at once."""
        for attempt in range(1, ATTEMPTS + 1):
            status = self._status_once(url, timeout)
            transient = isinstance(status, str) or status in TRANSIENT
            if not transient or attempt == ATTEMPTS:
                return status
            logger.info(f"{url} answered {status}; retrying ({attempt}/{ATTEMPTS - 1})")
            time.sleep(BACKOFF_SECONDS * attempt)
        return status

    @keyword("Link Should Be Reachable")
    def link_should_be_reachable(self, url, timeout=20):
        """Fails unless ``url`` answers with a 2xx/3xx status (or a known bot-block code)."""
        status = self._status(url, float(timeout))
        host = urllib.request.urlparse(url).hostname or ""
        allowed = next((codes for site, codes in BOT_BLOCKED.items() if host.endswith(site)), set())
        if isinstance(status, int) and (200 <= status < 400):
            logger.info(f"{status} {url}")
            return status
        if status in allowed:
            logger.warn(f"{url} answered {status}: bot protection, works in a real browser")
            return status
        raise AssertionError(f"Broken link: {url} -> {status}")

    @keyword("All Links Should Be Reachable")
    def all_links_should_be_reachable(self, urls, timeout=20):
        """Checks every URL and reports all broken ones together, not just the first."""
        broken = []
        for url in sorted(set(urls)):
            try:
                self.link_should_be_reachable(url, timeout)
            except AssertionError as err:
                broken.append(str(err))
        if broken:
            raise AssertionError(f"{len(broken)} broken link(s):\n" + "\n".join(broken))
        logger.info(f"All {len(set(urls))} links reachable")
