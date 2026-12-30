from urllib.request import HTTPSHandler
from scanforge.tls import check_certificate, local_context
from scanforge.analysis import note_page, reset
from scanforge.redirect import check_redirect
from scanforge.sqli import check_sqli
from scanforge.forms import form_links
import time
from scanforge.listing import check_listing
from scanforge.xss import check_xss
from scanforge.history import compare
from html.parser import HTMLParser
from urllib.error import HTTPError
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from scanforge.checks import check_headers, check_cookies, check_server
from scanforge.report import save_report

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

class LinkFinder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.links.append(href)

def make_opener(cookie):
    opener = build_opener(NoRedirect, HTTPSHandler(context=local_context()))
    if cookie:
        opener.addheaders.append(("Cookie", cookie))
    return opener

def scan(start, limit=60, cookie=""):
    first = urlsplit(start)
    if first.scheme not in ("http", "https") or first.hostname not in ("127.0.0.1", "localhost"):
        raise ValueError("Only 127.0.0.1 or localhost is allowed for now")

    if not first.path:
        start = first._replace(path="/").geturl()
    queue, seen, found, status = [start], {start}, {}, None
    visited = 0
    reset()
    for finding in check_certificate(start):
        found.setdefault(finding, []).append("/")
    while queue and visited < limit:
        url = queue.pop(0)
        visited += 1
        note_page(url)
        time.sleep(0.2)
        try:
            response = make_opener(cookie).open(url, timeout=5)
        except HTTPError as error:
            response = error
        status = status or response.status
        path = urlsplit(url).path or "/"

        for check in [check_headers, check_cookies, check_server]:
            for finding in check(response.headers):
                found.setdefault(finding, []).append(path)

        for finding in check_xss(url, make_opener(cookie)) + check_sqli(url, make_opener(cookie)) + check_redirect(url, make_opener(cookie)):
            found.setdefault(finding, []).append(path)

        finder = LinkFinder()
        if "text/html" in response.headers.get("Content-Type", ""):
            body = response.read(1_000_000).decode(errors="replace")
            for finding in check_listing(body):
                found.setdefault(finding, []).append(path)
            finder.feed(body)
            finder.links += form_links(body)
        if response.headers.get("Location"):
            finder.links.append(response.headers["Location"])

        for link in finder.links:
            new = urldefrag(urljoin(url, link))[0]
            same_site = urlsplit(new)[:2] == first[:2]
            if same_site and new not in seen and not any(w in new for w in ("logout", "csrf", "setup.php", "security.php")):
                seen.add(new)
                queue.append(new)

    findings = [f"{f} (on {', '.join(dict.fromkeys(p))})" for f, p in found.items()]
    print("Pages scanned:", visited)
    summary = compare(start, [f"{f} on {p}" for f, paths in found.items() for p in paths])
    page = save_report(start, status, findings).read_text(encoding="utf-8")
    return page.replace("</h2>", f"</h2><p><b>{summary}</b></p>", 1)
