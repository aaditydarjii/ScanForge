from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlencode, urlsplit

from scanforge.evidence import remember

MARKER = "https://scanforge.invalid/"  # not a real site, never visited

def check_redirect(url, opener):
    parts = urlsplit(url)
    params = parse_qsl(parts.query, keep_blank_values=True)
    findings = []
    for i, (name, _) in enumerate(params):
        test = params.copy()
        test[i] = (name, MARKER)
        address = parts._replace(query=urlencode(test)).geturl()
        try:
            response = opener.open(address, timeout=5)
        except HTTPError as error:
            response = error
        location = response.headers.get("Location", "")
        if 300 <= response.status < 400 and location.startswith(MARKER):
            findings.append(f"[OPEN REDIRECT] parameter '{name}' forwards to any site")
            remember(findings[-1], f"GET {address} redirected to {location}")
    return findings
