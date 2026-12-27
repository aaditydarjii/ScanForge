from urllib.request import urlopen
from urllib.error import HTTPError
from checks import check_headers, check_cookies, check_server

url = input("URL to scan (start with http:// or https://): ").strip()

if not url.startswith(("http://", "https://")):
    raise SystemExit("Wrong URL format")

try:
    response = urlopen(url, timeout=5)
except HTTPError as error:
    response = error
except Exception as error:
    raise SystemExit(f"Could not connect: {error}")

print("Status:", response.status)

findings = []
for check in [check_headers, check_cookies, check_server]:
    for finding in check(response.headers):
        print(finding)
        findings.append(finding)

from report import save_report
print("Report saved:", save_report(url, response.status, findings))
