from html import escape

from scanforge.analysis import TESTS
from scanforge.store import level, page_for, runs
from scanforge.ui import STYLE

LINKS = [("Scan", "/"), ("Dashboard", "/dashboard"), ("History", "/history"), ("Learn", "/learn"), ("About", "/about")]
COLOURS = {"High": "#b4232c", "Medium": "#b7791f", "Low": "#2c5282", "Info": "#718096"}

# name, severity, what, why, how ScanForge checks, fix, example, what it can miss
TOPICS = [
    ("Cross-site scripting (XSS)", "High",
     "A website places your input into a page as if it were part of the page's own code.",
     "Someone could send a link that runs their script in another user's browser, acting as that user.",
     "Sends a harmless marker containing <x> in each URL parameter and checks if it returns unencoded.",
     "Encode all input before showing it, and add a Content-Security-Policy.",
     "from html import escape\npage = '<p>' + escape(user_input) + '</p>'",
     "Stored XSS, DOM XSS and POST forms."),
    ("SQL injection", "High",
     "User input is joined into a database query, so it can change what the query does.",
     "Data could be read, changed or deleted.",
     "Adds a quote to each parameter and looks for a database error, or a crash that two quotes do not cause.",
     "Use parameterised queries so input is always treated as data.",
     "cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))",
     "Blind SQL injection and POST forms."),
    ("Open redirect", "Medium",
     "A page forwards visitors to whatever address is given in the URL.",
     "A trusted looking link can lead people to a fake login page.",
     "Puts a fake outside address in each parameter and checks whether the site redirects to it.",
     "Only redirect to addresses on an allowed list.",
     "if target not in {'/home', '/profile'}:\n    target = '/home'",
     "Redirects done by JavaScript."),
    ("Directory listing", "Medium",
     "The server shows the list of files inside a folder.",
     "Backups, settings or private files may be discovered.",
     "Looks for headings such as 'Index of /'.",
     "Turn off automatic indexing.",
     "# Nginx\nautoindex off;",
     "Custom listing pages."),
    ("Weak cookies", "Medium",
     "A cookie, often the login cookie, is missing safety flags.",
     "It is easier to steal or misuse, which can mean a stolen login.",
     "Reads Set-Cookie headers for HttpOnly, Secure and SameSite.",
     "Set all three flags on session cookies.",
     "Set-Cookie: session=...; HttpOnly; Secure; SameSite=Lax",
     "Cookies set only during login."),
    ("Missing security headers", "Low",
     "The server does not switch on protections built into the browser.",
     "Other attacks, such as framing or script injection, become easier.",
     "Checks for four headers in each response.",
     "Send the headers from the server or application.",
     "Content-Security-Policy: default-src 'self'\nX-Content-Type-Options: nosniff",
     "Headers that are present but badly configured."),
    ("Server version leak", "Info",
     "Response headers reveal which software and version the server runs.",
     "It helps someone look up known weaknesses for that version.",
     "Looks for numbers in the Server and X-Powered-By headers.",
     "Hide version details in the server settings.",
     "# Nginx\nserver_tokens off;",
     "Versions revealed inside page content."),
    ("HTTPS certificate", "Medium",
     "The certificate proves a site's identity and allows an encrypted connection.",
     "A bad or expired certificate causes warnings and weakens trust.",
     "Connects to HTTPS targets and checks trust and expiry.",
     "Use a certificate from a trusted authority and renew it in time.",
     "Free certificates: Let's Encrypt",
     "Weak settings such as old protocol versions."),
]

def add_menu(page):
    links = "".join(f'<a class="again" style="text-decoration:none" href="{url}">{name}</a>' for name, url in LINKS)
    return page.replace("<main>", f'<main><nav style="display:flex;gap:22px;flex-wrap:wrap;margin-bottom:28px">{links}</nav>', 1)

def layout(title, intro, body):
    return (f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{title} | ScanForge</title>{STYLE}<main><h1>{title}</h1><div class="line"></div><p>{intro}</p>{body}</main>')

def box(content):
    return f'<div class="box" style="margin:14px 0">{content}</div>'

def rating(score):
    return "Good" if score >= 80 else "Needs work" if score >= 50 else "At risk"

def history():
    data = runs()
    if not data:
        return layout("History", "Your past scans.", box("No scans saved yet. Run a scan first."))
    cards = ""
    for position, run in enumerate(data):
        older = next((r for r in data[position + 1:] if r["target"] == run["target"]), None)
        change = "First saved scan of this target" if not older else f"Score change since the previous scan: {run['score'] - older['score']:+d}"
        items = "".join(f"<li><b style='color:{COLOURS[level(f)]}'>{level(f)}</b> {escape(f)}</li>" for f in run["findings"])
        items = f"<ul>{items}</ul>" if items else "<p>No problem list saved for this scan.</p>"
        counts = " | ".join(f"{name}: {run[name]}" for name in COLOURS)
        cards += box(f"<b>{run['at']}</b><br>{escape(run['target'])}<br>"
                     f"Score <b>{run['score']}/100</b> ({rating(run['score'])})<br><small>{counts}<br>{change}</small>"
                     f"<details><summary>Show findings</summary>{items}</details>"
                     + "<p>"
                     + (f'<a class="btn" href="/download/run/{run["id"]}/html">Download report</a> ' if page_for(run["id"]) else "")
                     + f'<a class="btn" href="/download/run/{run["id"]}/csv">Download CSV</a> <a class="btn" href="/download/run/{run["id"]}/pdf">Download PDF</a></p>')
    return layout("History", f"{len(data)} saved scans, newest first.", cards)

def bar(label, value, biggest, colour):
    width = value * 100 // biggest if biggest else 0
    return (f'<div style="margin:12px 0"><small>{label}: {value}</small>'
            f'<div style="background:#ece7dc;border-radius:6px"><div style="width:{width}%;height:12px;background:{colour};border-radius:6px"></div></div></div>')

def dashboard():
    data = runs()
    if not data:
        return layout("Dashboard", "A summary of your scans.", box("No scans saved yet. Run a scan first."))
    latest = data[0]
    scores = [r["score"] for r in data]
    values = [("Scans", len(data)), ("Targets", len({r["target"] for r in data})), ("Latest score", latest["score"]),
              ("Average", sum(scores) // len(scores)), ("Best", max(scores)), ("Lowest", min(scores))]
    tiles = "".join(f'<div class="tile"><b>{value}</b>{name}</div>' for name, value in values)
    top = max(latest[name] for name in COLOURS)
    levels = "".join(bar(name, latest[name], top, colour) for name, colour in COLOURS.items())
    trend = "".join(bar(r["at"], r["score"], 100, "#b08d57") for r in reversed(data[:10]))
    seen = [(name, sum(any(f.startswith(tag) for f in r["findings"]) for r in data)) for name, tag, _, _ in TESTS]
    common = "".join(bar(name, count, len(data), "#1f2a44") for name, count in seen)
    urgent = [f for f in latest["findings"] if level(f) in ("High", "Medium")][:5]
    todo = "".join(f"<li>{escape(f)}</li>" for f in urgent) or "<li>No High or Medium problems in the latest scan.</li>"
    return layout("Dashboard", "A summary of your scans.",
                  f'<div class="tiles">{tiles}</div>'
                  f'<h2>Latest scan</h2>{box(f"{escape(latest["target"])}<br><small>{latest["at"]} | {rating(latest["score"])}</small>{levels}")}'
                  f'<h2>Fix these first</h2>{box(f"<ul>{todo}</ul>")}'
                  f'<h2>Score over time</h2>{box(f"<small>Last 10 scans. Higher is better.</small>{trend}")}'
                  f'<h2>Most frequent problems</h2>{box(f"<small>Number of scans in which each problem appeared.</small>{common}")}')

def learn():
    cards = ""
    for name, severity, what, why, check, fix, example, misses in TOPICS:
        cards += (f'<details class="card" style="border-left-color:{COLOURS[severity]}"><summary><b style="color:#1f2a44">{name}</b> ({severity})</summary>'
                  f'<p><b>What it is:</b> {escape(what)}</p><p><b>Why it matters:</b> {escape(why)}</p>'
                  f'<p><b>How ScanForge checks:</b> {escape(check)}</p><p><b>How to fix:</b> {escape(fix)}</p>'
                  f'<pre style="background:#f7f5f0;padding:12px;border-radius:6px;white-space:pre-wrap">{escape(example)}</pre>'
                  f'<p><small>Can miss: {escape(misses)}</small></p></details>')
    return layout("Learn", "Eight common problems in simple words. Open a topic to read it.", cards)

def about():
    body = box("<p>ScanForge is a web security scanner that checks a local website for common weaknesses. "
               "It explores pages and forms, then looks for cross-site scripting, SQL injection, open redirects, "
               "directory listing, weak cookies, missing security headers and server version leaks.</p>"
               "<p>Each scan gives a score out of 100, with evidence and a suggested fix for every finding. "
               "Results are saved, so you can see what improved since the last scan.</p>"
               "<p>It is made for beginners and developers who want to understand security problems, not just see a list of them. Every finding shows how serious it is and how confident the scanner is, and the Learn page explains each one in simple words.</p>"
               "<p>Scanning is gentle: it stays on your local site, pauses between pages and never submits password forms. It is written in Python and needs no extra libraries.</p>"
               "<p>A high score does not prove a site is secure. Scan only systems you own or have permission to test.</p>")
    return layout("About", "A simple web security scanner.", body)

def render(path):
    page = {"/history": history, "/dashboard": dashboard, "/learn": learn, "/about": about}.get(path)
    return page() if page else None
