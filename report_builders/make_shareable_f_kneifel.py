from pathlib import Path
import base64
import mimetypes
import re
import sys
import urllib.request


ROOT = Path(r"D:\AGICO-Customer-Inquiry-Research")
SOURCE = "reports/F_Kneifel_个人买家_背调报告_v1_20260810.html"
SOURCE_PATH = ROOT / SOURCE
OUTPUT = ROOT / "reports" / "F_Kneifel_个人买家_背调报告_v1_20260810_可分享本地版.html"
BACKGROUND = "https://agicoengineering.com/wp-content/uploads/2026/07/agicogroup_background.png"


html = SOURCE_PATH.read_text(encoding="utf-8")

existing_data_uri = None
if OUTPUT.exists():
    existing_html = OUTPUT.read_text(encoding="utf-8")
    match = re.search(r"background-image:url\('(data:image/[^']+)'\)", existing_html)
    if match:
        existing_data_uri = match.group(1)

if existing_data_uri:
    data_uri = existing_data_uri
    image_size = len(base64.b64decode(data_uri.split(",", 1)[1]))
else:
    request = urllib.request.Request(BACKGROUND, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        image = response.read()
        mime = response.headers.get_content_type() or mimetypes.guess_type(BACKGROUND)[0] or "image/png"
    data_uri = f"data:{mime};base64," + base64.b64encode(image).decode("ascii")
    image_size = len(image)

if BACKGROUND not in html:
    raise RuntimeError("Background URL not found in source report")

html = html.replace(BACKGROUND, data_uri)
html = html.replace(
    "<!DOCTYPE html>",
    "<!DOCTYPE html>\n<!-- 自包含本地分享版：背景图已内嵌，无需同目录附件 -->",
    1,
)
OUTPUT.write_text(html, encoding="utf-8")

resource_refs = re.findall(
    r'''(?:src|href)=["'](https?://[^"']+)["']|url\(["']?(https?://[^)"']+)["']?\)''',
    html,
    flags=re.I,
)
external = [url for pair in resource_refs for url in pair if url]
if external:
    raise RuntimeError(f"External resource dependencies remain: {external}")

print(OUTPUT)
print(f"embedded_image_bytes={image_size}")
print(f"output_bytes={OUTPUT.stat().st_size}")

sys.path.insert(0, str(ROOT / "agico-customer-inquiry-research"))
from validate import run_validation

validation = run_validation(str(OUTPUT))
if not validation.get("passed") or validation.get("level") != "pass":
    raise RuntimeError(f"Validation failed: {validation}")
print("validation_exit=0")
