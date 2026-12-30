SEEN = {}

DEFAULTS = {
    "[MISSING]": "The response did not include this header",
    "[WEAK COOKIE]": "The Set-Cookie header did not have this flag",
    "[INFO LEAK]": "The server sent this value in its headers",
    "[DIRECTORY": "The page title or heading matched a folder listing",
}

def remember(finding, proof):
    SEEN[finding] = proof

def evidence_for(finding):
    key = finding.split(" (on ")[0]
    if key in SEEN:
        return SEEN[key]
    for tag, text in DEFAULTS.items():
        if key.startswith(tag):
            return text
    return "No evidence recorded"

def confidence_for(finding):
    sure = ("[MISSING]", "[WEAK COOKIE]", "[INFO LEAK]", "[CERTIFICATE")
    if "server error" in finding:
        return "Low"
    return "High" if finding.startswith(sure) else "Medium"
