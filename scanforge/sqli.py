import re
from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlencode, urlsplit

from scanforge.evidence import remember

ERRORS = r"error in your sql syntax|sqlite3\.OperationalError|unclosed quotation mark|syntax error at or near"

def fetch(url, opener):
    try:
        response = opener.open(url, timeout=5)
    except HTTPError as error:
        response = error
    text = response.read(1_000_000).decode(errors="replace")
    has_error = re.search(ERRORS, text, re.IGNORECASE) is not None
    return getattr(response, "status", 200), has_error

def check_sqli(url, opener):
    parts = urlsplit(url)
    params = parse_qsl(parts.query, keep_blank_values=True)
    if not params:
        return []
    status, has_error = fetch(url, opener)
    if has_error or status >= 500:
        return []

    def with_value(i, value):
        test = params.copy()
        test[i] = (test[i][0], value)
        return parts._replace(query=urlencode(test)).geturl()

    findings = []
    for i, (name, value) in enumerate(params):
        bad = with_value(i, value + "'")
        status, has_error = fetch(bad, opener)
        if has_error:
            findings.append(f"[POSSIBLE SQLI] parameter '{name}' causes a database error")
            remember(findings[-1], f"GET {bad} returned a database error")
        elif status == 500 and fetch(with_value(i, value + "''"), opener)[0] < 500:
            findings.append(f"[POSSIBLE SQLI] parameter '{name}' causes a server error")
            remember(findings[-1], f"GET {bad} returned 500 with one quote, but not with two")
    return findings
