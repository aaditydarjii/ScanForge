# ScanForge

**A beginner-friendly web security scanner that explains what it finds.**

ScanForge crawls a locally hosted website, checks for common weaknesses and produces a clear report with severity, confidence, evidence and a suggested fix. It is written in Python using only the standard library.

> A learning project built during a cyber security internship. It is not a replacement for established scanners.

## Features

- Crawls links and GET forms on the same site
- Ranks findings by severity, with evidence and fix advice
- Compares each scan with the previous one (fixed, new, still open)
- Accepts a session cookie for pages behind a login
- Simple web interface with a permission check

## Checks

| Check | Severity |
| --- | --- |
| Reflected XSS (possible) | High |
| SQL injection (possible) | High |
| Open redirect | Medium |
| Directory listing | Medium |
| Cookies without HttpOnly, Secure or SameSite | Medium |
| Missing security headers | Low |
| Server version disclosure | Info |

## Quick start

Requires Python 3 (developed on 3.14). Nothing else to install.

~~~bash
git clone https://github.com/aaditydarjii/ScanForge.git
cd ScanForge
python3 testlab.py &     # deliberately unsafe practice site
python3 app.py
~~~

Open `http://127.0.0.1:5050` and scan `http://127.0.0.1:8001`.

On Windows (not yet tested) use `start python testlab.py`, then `python app.py`.

## How it works

~~~
Web page -> Crawler -> Checks -> History (SQLite) -> HTML report
~~~

## Project structure

| File | Purpose |
| --- | --- |
| `app.py` | Web interface |
| `scanner.py` | Crawler and scan control |
| `checks.py`, `listing.py` | Passive checks |
| `xss.py`, `sqli.py`, `redirect.py` | Active checks |
| `forms.py` | Reads GET forms |
| `report.py`, `ui.py` | Report and design |
| `evidence.py`, `fixes.py` | Evidence, confidence and fix advice |
| `history.py` | Scan comparison |
| `testlab.py` | Practice site |

## Testing

~~~bash
python3 -m unittest test_checks test_active test_sqli500 test_redirect
~~~

**DVWA, security level Low**

- Found: reflected XSS, SQL injection (low confidence), open redirect
- Missed: blind SQL injection, stored XSS, DOM XSS, command injection and file inclusion, among others

Scanning has been tried on Kali Linux and, with an earlier version, on macOS.

## Limitations

- Scans only `127.0.0.1` and `localhost`, up to 60 pages
- No automatic login, POST form testing or JavaScript execution
- XSS and SQL injection results need manual confirmation
- A clean report does not mean a site is secure

## Responsible use

Scan only systems you own or have written permission to test.

## Author

**Aditya** ([@aaditydarjii](https://github.com/aaditydarjii))

Developed with guidance and code from an AI assistant (Claude).
