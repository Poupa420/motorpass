"""One printable file: README + chapters + drawings. Needs pandoc, weasyprint, mutool."""
import re
import subprocess
from pathlib import Path

D = Path(__file__).parent
R = D.parent
css = D / "book.css"
css.write_text("""@page{size:A4;margin:17mm 16mm;@bottom-right{content:counter(page);font:8pt sans-serif}@bottom-left{content:'MotorPass Rev F. Design only: not built, not measured.';font:8pt sans-serif;color:#666}}
img{width:100%}body{font:9.6pt/1.42 'DejaVu Sans',sans-serif;color:#1c2126}h1{font-size:19pt;margin-top:26pt;color:#1f3a56;break-after:avoid}h2{font-size:12.5pt;color:#1f3a56;margin:14pt 0 4pt;break-after:avoid}
table{border-collapse:collapse;width:100%;font-size:8.3pt;margin:6pt 0}th,td{border:.5pt solid #9aa5b1;padding:3pt 5pt;text-align:left;vertical-align:top}th{background:#e6ebf1}tr{break-inside:avoid}code{font-size:8.3pt}""")
html, a = D / "_book.html", D / "_a.pdf"
subprocess.run(["pandoc", "-s", "-f", "gfm", "-M", "title= ", "-c", css.name, "-o", html, R / "README.md", *sorted(D.glob("0*.md"))], check=True)
html.write_text(re.sub(r'href="(?!http|#|[^"]*css)(?:\./)?([^"]+)"', r'href="https://github.com/Poupa420/motorpass/blob/main/design/rev_f/\1"', html.read_text().replace('src="renders', 'src="../renders')))   # no local paths in the PDF
subprocess.run(["weasyprint", "-q", html, a], check=True)
subprocess.run(["mutool", "merge", "-o", R / "MotorPass_RevF_design_book.pdf", a, R / "drawings/MotorPass_revF_drawings.pdf"], check=True)
for f in (html, a, css):
    f.unlink()
