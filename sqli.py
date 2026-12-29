from evidence import remember
import re
from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlencode, urlsplit

ERRORS = r"error in your sql syntax|sqlite3\.OperationalError|unclosed quotation mark|syntax error at or near"

def has_error(url, opener):
    try:
        response = opener.open(url, timeout=5)
    except HTTPError as error:
        response = error
    text = response.read(1_000_000).decode(errors="replace")
    return re.search(ERRORS, text, re.IGNORECASE) is not None

def check_sqli(url, opener):
    parts = urlsplit(url)
    params = parse_qsl(parts.query, keep_blank_values=True)
    if not params or has_error(url, opener):
        return []
    findings = []
    for i, (name, value) in enumerate(params):
        test = params.copy()
        test[i] = (name, value + "'")
        if has_error(parts._replace(query=urlencode(test)).geturl(), opener):
            findings.append(f"[POSSIBLE SQLI] parameter '{name}' causes a database error")
            remember(findings[-1], f"GET {parts._replace(query=urlencode(test)).geturl()} returned a database error")
    return findings
