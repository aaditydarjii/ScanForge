import re

def check_listing(html):
    pattern = r"<(title|h1)>\s*(Index of /|Directory listing for /)"
    if re.search(pattern, html, re.IGNORECASE):
        return ["[DIRECTORY LISTING] folder contents are visible"]
    return []
