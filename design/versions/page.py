"""design/README.md -> MotorPass_design_versions.pdf. Needs pandoc, weasyprint."""
import re
import subprocess
from pathlib import Path

D = Path(__file__).parents[1]
CSS = """@page{size:A4;margin:15mm;@bottom-right{content:counter(page);font:8pt sans-serif}@bottom-left{content:'MotorPass design versions. Design only: nothing built.';font:8pt sans-serif;color:#666}}
body{font:9.8pt/1.42 'DejaVu Sans',sans-serif;color:#1c2126}h1{font-size:20pt;color:#1f3a56;margin:0 0 6pt}h2{font-size:13pt;color:#1f3a56;margin:13pt 0 4pt;break-after:avoid}img{width:100%}p{margin:5pt 0}
table{border-collapse:collapse;width:100%;font-size:8.2pt}th,td{border:.5pt solid #9aa5b1;padding:3pt 4pt;text-align:left;vertical-align:top}th{background:#e6ebf1}tr{break-inside:avoid}a{color:#1f3a56}"""
body = subprocess.run(["pandoc", "-f", "gfm", D / "README.md"], capture_output=True, text=True, check=True).stdout
body = re.sub(r'href="(?!http|#)([^"]+)"', r'href="https://github.com/Poupa420/motorpass/blob/main/design/\1"', body)
html = f"<html><head><meta charset='utf-8'><title>MotorPass design versions</title><style>{CSS}</style></head><body>{body}</body></html>"
subprocess.run(["weasyprint", "-q", "-u", str(D) + "/", "-", D / "MotorPass_design_versions.pdf"], input=html, text=True, check=True)
