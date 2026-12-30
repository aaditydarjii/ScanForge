import socket
import ssl
import time
from urllib.parse import urlsplit

from scanforge.evidence import remember

def fetch_expiry(host, port):
    context = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=5) as raw:
        with context.wrap_socket(raw, server_hostname=host) as secure:
            return ssl.cert_time_to_seconds(secure.getpeercert()["notAfter"])

def local_context():
    # Lets the scan continue on a bad local certificate; the check below reports it.
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context

def check_certificate(url):
    parts = urlsplit(url)
    if parts.scheme != "https":
        return []
    try:
        days = int((fetch_expiry(parts.hostname, parts.port or 443) - time.time()) // 86400)
    except ssl.SSLCertVerificationError as error:
        finding = "[CERTIFICATE] certificate is not trusted"
        remember(finding, getattr(error, "verify_message", str(error)))
        return [finding]
    except ssl.SSLError as error:
        finding = "[CERTIFICATE] secure connection failed"
        remember(finding, str(error))
        return [finding]
    if days < 30:
        finding = "[CERTIFICATE] certificate expires soon"
        remember(finding, f"{days} days left")
        return [finding]
    return []
