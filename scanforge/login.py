from html.parser import HTMLParser
from http.cookiejar import CookieJar
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, HTTPSHandler, build_opener

from scanforge.tls import local_context

LOCAL = ("127.0.0.1", "localhost")

def require_local(url):
    if urlsplit(url).hostname not in LOCAL:
        raise ValueError("Login is only allowed on 127.0.0.1 or localhost")

class LocalRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        require_local(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)

class LoginForm(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current, self.found = None, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.current = {"action": a.get("action") or "", "fields": {}, "user": None, "password": None}
        elif tag == "input" and self.current and a.get("name"):
            kind, name = (a.get("type") or "text").lower(), a["name"]
            if kind == "password":
                self.current["password"] = name
            elif kind in ("text", "email") and not self.current["user"]:
                self.current["user"] = name
            if kind not in ("checkbox", "radio", "reset", "button", "file"):
                self.current["fields"][name] = a.get("value") or ""

    def handle_endtag(self, tag):
        if tag == "form" and self.current:
            if self.current["password"] and not self.found:
                self.found = self.current
            self.current = None

def find_login(html):
    parser = LoginForm()
    parser.feed(html)
    return parser.found

def login(url, username, password):
    require_local(url)
    jar = CookieJar()
    opener = build_opener(HTTPCookieProcessor(jar), LocalRedirect, HTTPSHandler(context=local_context()))
    form = find_login(opener.open(url, timeout=10).read().decode(errors="replace"))
    if not form or not form["user"]:
        raise ValueError("No login form found on that page")
    fields = form["fields"]
    fields[form["user"]], fields[form["password"]] = username, password
    target = urljoin(url, form["action"])
    require_local(target)
    reply = opener.open(target, urlencode(fields).encode(), timeout=10)
    if find_login(reply.read().decode(errors="replace")):
        raise ValueError("Login failed: check the username and password")
    return {cookie.name: cookie.value for cookie in jar}

def build_cookie(form, target):
    def value(name):
        return form.get(name, [""])[0].strip()

    typed, url = value("cookie"), value("login_url")
    if not url:
        return typed
    if urlsplit(url)[:2] != urlsplit(target)[:2]:
        raise ValueError("The login page must be on the same site you are scanning")
    cookies = login(url, value("username"), value("password"))
    cookies.update(dict(part.strip().split("=", 1) for part in typed.split(";") if "=" in part))
    return "; ".join(f"{name}={val}" for name, val in cookies.items())
