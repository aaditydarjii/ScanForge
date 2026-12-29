HEADERS = ["Content-Security-Policy", "X-Frame-Options",
           "X-Content-Type-Options", "Referrer-Policy"]

def check_headers(headers):
    return [f"[MISSING] {name}" for name in HEADERS if name not in headers]

def check_cookies(headers):
    findings = []
    for cookie in headers.get_all("Set-Cookie") or []:
        parts = cookie.split(";")
        cookie_name = parts[0].split("=")[0]
        flags = [p.split("=")[0].strip().lower() for p in parts[1:]]
        for flag in ["HttpOnly", "Secure", "SameSite"]:
            if flag.lower() not in flags:
                findings.append(f"[WEAK COOKIE] {cookie_name} has no {flag}")
    return findings

def check_server(headers):
    findings = []
    for name in ["Server", "X-Powered-By"]:
        value = headers.get(name)
        if value and any(ch.isdigit() for ch in value):
            findings.append(f"[INFO LEAK] {name}: {value}")
    return findings
