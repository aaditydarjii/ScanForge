import textwrap

from scanforge.fixes import fix_for
from scanforge.store import level

def build_pdf(lines):
    pages, current, y = [], [], 800
    for text, size, bold in lines:
        for part in textwrap.wrap(text, 900 // size) or [""]:
            if y < 50:
                pages.append(current)
                current, y = [], 800
            safe = part.encode("latin-1", "replace").decode("latin-1")
            safe = safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            current.append(f"BT /F{2 if bold else 1} {size} Tf 50 {y} Td ({safe}) Tj ET")
            y -= size + 6
    pages.append(current)

    kids = " ".join(f"{5 + 2 * i} 0 R" for i in range(len(pages)))
    objects = ["<< /Type /Catalog /Pages 2 0 R >>",
               f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"]
    for i, page in enumerate(pages):
        stream = "\n".join(page)
        objects.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                       f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {6 + 2 * i} 0 R >>")
        objects.append(f"<< /Length {len(stream.encode('latin-1'))} >>\nstream\n{stream}\nendstream")

    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n{body}\nendobj\n".encode("latin-1")
    start = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += "".join(f"{offset:010d} 00000 n \n" for offset in offsets).encode()
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode()
    return bytes(out)

def pdf_report(run):
    lines = [("ScanForge Report", 20, True), (f"Target: {run['target']}", 11, False),
             (f"Date: {run['at']}", 11, False), (f"Security score: {run['score']}/100", 14, True),
             (" | ".join(f"{name}: {run[name]}" for name in ("High", "Medium", "Low", "Info")), 11, False),
             ("", 10, False)]
    order = ["High", "Medium", "Low", "Info"]
    for finding in sorted(run["findings"], key=lambda f: order.index(level(f))):
        lines += [(f"{level(finding)}: {finding}", 11, True), (f"Fix: {fix_for(finding)}", 10, False), ("", 10, False)]
    lines.append(("A high score does not prove a site is secure.", 9, False))
    return build_pdf(lines)
