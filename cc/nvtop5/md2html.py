import argparse
import html as htmllib
import re
from pathlib import Path

STYLE = "body{font-family:Calibri,Arial,sans-serif;font-size:11pt;max-width:900px;margin:2em auto}h2{font-size:15pt}h3{font-size:13pt}h4{font-size:11.5pt}"


def inline(text):
    text = htmllib.escape(text, quote=False)
    text = re.sub(r"\[([^\[\]]+)\]\(([^)]+)\)", lambda m: '<a href="' + m.group(2) + '">' + m.group(1) + "</a>", text)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


def md_to_html(md, title):
    out = []
    depth = 0
    for line in md.split("\n"):
        m = re.match(r"^( *)- (.*)$", line)
        if m:
            want = len(m.group(1)) // 2 + 1
            while depth < want:
                out.append("<ul>")
                depth += 1
            while depth > want:
                out.append("</ul>")
                depth -= 1
            out.append("<li>" + inline(m.group(2)) + "</li>")
            continue
        while depth > 0:
            out.append("</ul>")
            depth -= 1
        m = re.match(r"^(#+) (.*)$", line)
        if m:
            level = min(len(m.group(1)) + 1, 4) if len(m.group(1)) > 1 else 2
            out.append("<h%d>%s</h%d>" % (level, inline(m.group(2)), level))
        elif line.strip():
            out.append("<p>" + inline(line) + "</p>")
    while depth > 0:
        out.append("</ul>")
        depth -= 1
    body = "\n".join(out)
    return "<!DOCTYPE html><html><head><meta charset='utf-8'><title>" + title + "</title><style>" + STYLE + "</style></head><body>\n" + body + "\n</body></html>\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    args = ap.parse_args()
    src = Path(args.md)
    html_path = src.with_name(src.stem + "_email.html")
    html_path.write_text(md_to_html(src.read_text(encoding="utf-8"), src.stem), encoding="utf-8")
    print(html_path)


if __name__ == "__main__":
    main()
