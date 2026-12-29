from scanforge.evidence import remember
import secrets
from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlencode, urlsplit

def check_xss(url, opener):
    parts = urlsplit(url)
    params = parse_qsl(parts.query, keep_blank_values=True)
    findings = []
    for i, (name, _) in enumerate(params):
        marker = f"sf{secrets.token_hex(4)}<x>"
        test = params.copy()
        test[i] = (name, marker)
        try:
            response = opener.open(parts._replace(query=urlencode(test)).geturl(), timeout=5)
        except HTTPError as error:
            response = error
        is_html = "text/html" in response.headers.get("Content-Type", "")
        if is_html and marker in response.read(1_000_000).decode(errors="replace"):
            findings.append(f"[POSSIBLE XSS] parameter '{name}' is not encoded")
            remember(findings[-1], f"GET {response.geturl()} returned {marker} unchanged")
    return findings
