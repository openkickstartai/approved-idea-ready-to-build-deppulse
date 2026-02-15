"""DepPulse core library — dependency health scoring via PyPI API."""
import re
import json
import datetime
import urllib.request


def parse_requirements(text):
    """Parse requirements.txt content into a list of package names."""
    packages = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        match = re.match(r"^([A-Za-z0-9_.-]+)", line)
        if match:
            packages.append(match.group(1).lower())
    return packages


def fetch_package_info(name):
    """Fetch package metadata from the PyPI JSON API."""
    url = f"https://pypi.org/pypi/{name}/json"
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except Exception as exc:
        return {"error": str(exc), "info": {"name": name}}


def compute_health(pypi_data):
    """Compute a health report dict from PyPI metadata."""
    if "error" in pypi_data:
        return {"name": pypi_data.get("info", {}).get("name", "unknown"),
                "score": 0, "alert": "CRITICAL",
                "reason": f"Cannot fetch: {pypi_data['error']}"}
    info = pypi_data["info"]
    name = info.get("name", "unknown")
    releases = pypi_data.get("releases", {})
    latest_date = None
    for files in releases.values():
        for f in files:
            ut = f.get("upload_time")
            if ut:
                dt = datetime.datetime.fromisoformat(ut[:19])
                if latest_date is None or dt > latest_date:
                    latest_date = dt
    now = datetime.datetime.utcnow()
    days_old = (now - latest_date).days if latest_date else 9999
    freshness = (40 if days_old < 30 else 32 if days_old < 90 else
                 24 if days_old < 180 else 16 if days_old < 365 else
                 8 if days_old < 730 else 0)
    n = len(releases)
    maturity = (30 if n > 20 else 24 if n > 10 else
                18 if n > 5 else 12 if n > 2 else 6)
    meta = 0
    meta += 10 if info.get("home_page") or info.get("project_url") else 0
    meta += 10 if info.get("license") else 0
    meta += 10 if info.get("summary") else 0
    score = freshness + maturity + meta
    if days_old > 730:
        alert, reason = "CRITICAL", f"No release in {days_old} days"
    elif days_old > 365:
        alert, reason = "WARNING", f"No release in {days_old} days"
    elif days_old > 180:
        alert, reason = "INFO", f"Last release {days_old} days ago"
    else:
        alert, reason = "OK", "Healthy"
    return {"name": name, "score": score, "alert": alert, "reason": reason,
            "days_since_release": days_old, "total_releases": n,
            "version": info.get("version", "unknown")}


def scan_dependencies(deps):
    """Scan a list of package names and return a list of health reports."""
    return [compute_health(fetch_package_info(d)) for d in deps]
