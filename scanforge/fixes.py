FIXES = {
    "[CERTIFICATE]": "Install a valid certificate from a trusted authority and renew it in time",
    "[OPEN REDIRECT]": "Only redirect to addresses on an allowed list",
    "[POSSIBLE SQLI]": "Use parameterised queries, never join user input into SQL",
    "[DIRECTORY LISTING]": "Turn off directory listing (auto-index) on the server",
    "[POSSIBLE XSS]": "Encode user input before showing it (Python: html.escape)",
    "Content-Security-Policy": "Send the header. Start with: default-src 'self'",
    "X-Frame-Options": "Send the header with value DENY",
    "X-Content-Type-Options": "Send the header with value nosniff",
    "Referrer-Policy": "Send: strict-origin-when-cross-origin",
    "no HttpOnly": "Add HttpOnly to the cookie",
    "no Secure": "Add Secure and serve the site over HTTPS",
    "no SameSite": "Add SameSite=Lax to the cookie",
    "[INFO LEAK]": "Hide version numbers in the server settings",
}

def fix_for(finding):
    for key, advice in FIXES.items():
        if key in finding:
            return advice
    return "Review this finding manually"
