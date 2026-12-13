import os
import shutil
import subprocess
from pathlib import Path

from .loader import ResumeError

BROWSER_NAMES = [
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "chrome",
    "msedge",
    "microsoft-edge",
]

# usual install places when the browser is not in PATH
BROWSER_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def find_browser():
    custom = os.environ.get("YAMLCV_BROWSER")
    if custom:
        return custom
    for name in BROWSER_NAMES:
        found = shutil.which(name)
        if found:
            return found
    for path in BROWSER_PATHS:
        if Path(path).exists():
            return path
    return None


def html_to_pdf(html_path, pdf_path, browser=None):
    browser = browser or find_browser()
    if not browser:
        raise ResumeError(
            "no Chrome or Chromium found for PDF. Install one, or set YAMLCV_BROWSER=/path/to/browser, "
            "or just open the HTML file and press Print (Save as PDF)"
        )
    html_path = Path(html_path).resolve()
    pdf_path = Path(pdf_path).resolve()
    # old pdf from the last run would hide a failed export
    pdf_path.unlink(missing_ok=True)
    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--print-to-pdf-no-header",  # same thing for older chrome
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ResumeError(f"could not run browser {browser}: {e}") from None
    if result.returncode != 0 or not pdf_path.exists():
        raise ResumeError(f"browser failed to make PDF:\n{result.stderr.strip()}")
    return pdf_path
