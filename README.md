# ScanForge

A beginner web security scanner. It crawls a local site and reports findings with severity, confidence, evidence and a suggested fix.

## Checks
- Missing security headers
- Cookies without HttpOnly, Secure or SameSite
- Server version disclosure
- Directory listing
- Possible reflected XSS
- Possible SQL injection
- Open redirect

## Run it
Needs Python 3. No extra libraries.

Kali, Linux, macOS:

    python3 testlab.py &
    python3 app.py

Windows (not tested yet):

    start python testlab.py
    python app.py

Open http://127.0.0.1:5050 and scan http://127.0.0.1:8001

## Tests

    python3 -m unittest test_checks test_active test_sqli500 test_redirect

## Test results
- Practice site: tested on Kali Linux and macOS (Apple Silicon)
- DVWA, security Low: found reflected XSS, SQL injection (low confidence) and open redirect
- DVWA: missed blind SQL injection, stored XSS, DOM XSS, command injection and file inclusion, among others

## Limitations
- Scans only 127.0.0.1 and localhost, up to 60 pages
- Login needs a session cookie copied in by hand
- No POST form testing and no JavaScript execution
- XSS and SQL injection findings need manual confirmation

## Legal
Scan only systems you own or have permission to test.

## Help used
Developed with guidance and code from an AI assistant (Claude).
