# ScanForge

A beginner web security scanner. It crawls a local site, runs passive checks and a basic XSS test and creates an HTML report with suggested fixes.

Each finding shows severity, confidence and evidence.

## Checks
- Missing security headers
- Cookies without HttpOnly, Secure or SameSite
- Server version disclosure
- Open redirect
- Possible SQL injection (error based)
- Directory listing
- Possible reflected XSS in URL parameters

## Run
Terminal 1 (practice site):

    python3 testlab.py

Terminal 2 (scanner):

    python3 app.py

Open http://127.0.0.1:5050

## Limitations
- Scans only 127.0.0.1 and localhost
- Up to 20 pages
- No login support, no JavaScript crawling
- XSS and SQL injection checks cover links and GET forms, not POST forms
- SQL injection check only detects visible database errors in URL parameters

## Tested on
- Kali Linux (VMware Fusion, Apple Silicon)
- macOS (Apple Silicon)

Other operating systems are not tested yet.

## Legal
Scan only systems you own or have permission to test.

## DVWA results
Tested on the Kali DVWA package, security level Low.

- Found: reflected XSS, SQL injection (low confidence), open redirect
- Missed: blind SQL injection, stored XSS, DOM XSS, command injection, and file inclusion, among others
