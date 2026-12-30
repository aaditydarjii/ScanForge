<div align="center">

# ScanForge

**A beginner-friendly web security scanner that explains what it finds**

![Python](https://img.shields.io/badge/Python-3-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-success)
![Status](https://img.shields.io/badge/status-learning%20project-b08d57)

[Features](#features) · [Quick start](#quick-start) · [Scoring](#security-score) · [Results](#test-results) · [Roadmap](#roadmap)

</div>

---

## Overview

ScanForge crawls a locally hosted website, checks it for common weaknesses and produces a clear report: **what is wrong, how serious it is and how to fix it**.

It was built during a cyber security internship to learn how scanners work. It does not replace established tools such as ZAP or Burp Suite.

## Features

- Dashboard with totals, score trend and most frequent problems
- Scan history with score changes and findings
- Learn page explaining each problem and its fix
- Download the report (HTML) or results (CSV)
- Crawls links and GET forms on the same site
- Security score out of 100 with a risk ring
- Severity, confidence, evidence and fix advice for each finding
- Comparison with the previous scan: fixed, new and still open
- Optional session cookie for pages behind a login
- Uses only the Python standard library

## Checks

| Check | What it means | Severity |
| --- | --- | --- |
| Reflected XSS (possible) | Input may run as code in the page | High |
| SQL injection (possible) | Input may reach the database query | High |
| Open redirect | Links can forward users to any site | Medium |
| Directory listing | Folder contents are visible | Medium |
| Cookie safety | Missing HttpOnly, Secure or SameSite | Medium |
| Security headers | Browser protections are not enabled | Low |
| Server version | Software versions are revealed | Info |

## Quick start

Requires [Python 3](https://www.python.org/downloads/) (developed on 3.14).

~~~bash
git clone https://github.com/aaditydarjii/ScanForge.git
cd ScanForge
python3 testlab.py &     # practice site, unsafe on purpose
python3 app.py           # scanner
~~~

Open `http://127.0.0.1:5050`, confirm permission and scan `http://127.0.0.1:8001`.

On Windows (not yet tested): `start python testlab.py`, then `python app.py`.

## How it works

~~~mermaid
flowchart LR
    A[Target URL] --> B[Crawler]
    B --> C[Security checks]
    C --> D[History in SQLite]
    D --> E[HTML report]
~~~

## Security score

The score starts at 100. Points are removed once for each type of problem found.

| Problem | Points |
| --- | --- |
| XSS, SQL injection | 25 each |
| Open redirect, directory listing, cookies, headers | 10 each |
| Server version | 5 |

This is ScanForge's own simple rule, not an industry standard. A high score does not prove a site is secure.

## Project structure

~~~
app.py          Web interface (start here)
testlab.py      Practice site
scanforge/      Crawler, checks, report and history
tests/          Automated tests
~~~

## Running the tests

~~~bash
python3 -m unittest discover tests
~~~

## Test results

Tested against [DVWA](https://github.com/digininja/DVWA) at security level *Low*.

| Found | Missed (among others) |
| --- | --- |
| Reflected XSS | Stored and DOM XSS |
| SQL injection (low confidence) | Blind SQL injection |
| Open redirect | Command injection, file inclusion |

Scanning has been tried on Kali Linux and, with an earlier version, on macOS.

## Limitations

- Scans only `127.0.0.1` and `localhost`, up to 60 pages
- No automatic login, POST form testing or JavaScript execution
- XSS and SQL injection findings need manual confirmation

## Roadmap

- [ ] Test on Windows
- [ ] Automatic login and safe POST form testing
- [ ] SSL certificate checks
- [ ] PDF export

## Responsible use

Scan only systems you own or have written permission to test.

## Author

**Aadity Darji** ([@aaditydarjii](https://github.com/aaditydarjii))

Developed with guidance and code from an AI assistant (Claude).

