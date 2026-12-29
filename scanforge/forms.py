from html.parser import HTMLParser
from urllib.parse import urlencode

class FormFinder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.action, self.fields = [], "", None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form" and (a.get("method") or "get").lower() == "get":
            self.action, self.fields = a.get("action") or "", {}
        elif tag in ("input", "textarea", "select") and self.fields is not None:
            if a.get("type") == "password":
                self.fields = None  # never submit password forms
            elif a.get("name") and a.get("type") not in ("file", "reset", "button"):
                self.fields[a["name"]] = a.get("value") or "test"

    def handle_endtag(self, tag):
        if tag == "form" and self.fields:
            base = self.action.split("#")[0].split("?")[0]
            self.links.append(base + "?" + urlencode(self.fields))
        if tag == "form":
            self.fields = None

def form_links(html):
    finder = FormFinder()
    finder.feed(html)
    return finder.links
