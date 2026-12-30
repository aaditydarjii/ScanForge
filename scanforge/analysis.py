PAGES = []

# name, finding starts with, points lost, needs a URL parameter
TESTS = [
    ("Cross-site scripting (XSS)", "[POSSIBLE XSS]", 25, True),
    ("SQL injection", "[POSSIBLE SQLI]", 25, True),
    ("Open redirect", "[OPEN REDIRECT]", 10, True),
    ("Directory listing", "[DIRECTORY", 10, False),
    ("Cookie safety", "[WEAK COOKIE]", 10, False),
    ("Security headers", "[MISSING]", 10, False),
    ("Server version leak", "[INFO LEAK]", 5, False),
    ("HTTPS certificate", "[CERTIFICATE]", 10, False),
]

def reset():
    PAGES.clear()

def note_page(url):
    PAGES.append(url)

def analysis_html(findings):
    score, rows = 100, ""
    with_params = sum("?" in url for url in PAGES)
    for name, tag, points, needs_params in TESTS:
        count = sum(f.startswith(tag) for f in findings)
        if count:
            score -= points
            result, colour = f"Issues found ({count})", "#b4232c"
        elif tag == "[CERTIFICATE]" and not any(u.startswith("https:") for u in PAGES):
            result, colour = "Not tested (not HTTPS)", "#718096"
        elif needs_params and not with_params:
            result, colour = "Not tested (no parameters)", "#718096"
        else:
            result, colour = "No issue detected", "#2f855a"
        rows += f'<tr><td>{name}</td><td style="color:{colour}">{result}</td></tr>'
    if score >= 80:
        rating, shade = "Good", "#2f855a"
    elif score >= 50:
        rating, shade = "Needs work", "#b7791f"
    else:
        rating, shade = "At risk", "#b4232c"
    return (f'<div class="box" style="margin-top:20px;text-align:center">'
            f'<small>SECURITY SCORE</small>'
            f'<div style="width:180px;height:180px;margin:14px auto;border-radius:50%;display:flex;align-items:center;justify-content:center;'
            f'background:conic-gradient(#b4232c {100 - score}%, #ece7dc 0)">'
            f'<div style="width:140px;height:140px;border-radius:50%;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center">'
            f'<span style="font:44px Georgia,serif;color:{shade}">{score}</span><small>out of 100</small></div></div>'
            f'<div style="color:#b4232c">Risk: {100 - score}%</div>'
            f'<b style="color:{shade}">{rating}</b><br>'
            f'<small>Based only on the tests below. A high score does not prove a site is secure.</small></div>'
            f'<div class="box" style="margin-top:20px"><b>Security analysis</b><br>'
            f'<small>Pages scanned: {len(PAGES)} | With parameters: {with_params}</small>'
            f'<table style="width:100%;text-align:left;margin-top:8px">{rows}</table></div>')
