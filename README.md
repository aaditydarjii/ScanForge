# ScanForge

A beginner web security scanner. It crawls a local site, runs passive checks and a basic XSS test and creates an HTML report with suggested fixes.

## Checks
- Missing security headers
- Cookies without HttpOnly, Secure or SameSite
- Server version disclosure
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
- XSS check covers only URL parameters in links, not forms
- No SQL injection check yet

## Tested on
- Kali Linux (VMware Fusion, Apple Silicon)

Other operating systems are not tested yet.

## Legal
Scan only systems you own or have permission to test.
