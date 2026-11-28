# tools/import_faculty.py
# Updates the professors in data/offices.csv from AUI's OFFICIAL faculty pages (aui.ma/faculty).
# For each professor it keeps: name, title, school, office (building + room), office hours, extension, email.
#
# Run it from the project folder (needs internet):   py tools/import_faculty.py
#
# Rules (the team's "never invent data" rule):
# - Everything comes from aui.ma. Nothing is guessed.
# - Professors already in offices.csv who are NOT on aui.ma (for example from the catalog or Outlook) are kept.
# - If aui.ma gives no office but our old row had one (from an Outlook signature), the old office is kept.

import csv
import json
import re
import sys
import unicodedata
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
PROJECT = Path(__file__).parent.parent
OFFICES = PROJECT / "data" / "offices.csv"
UA = {"User-Agent": "Mozilla/5.0 (Baousala student campus-directory project)"}


def get(url):
    request = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(request, timeout=30).read().decode("utf-8", "replace")


class PageText(HTMLParser):
    """Collects the visible text of a page (skips menus, scripts, styles), the h1 title and email links."""
    SKIP = {"script", "style", "noscript", "header", "footer", "nav"}

    def __init__(self):
        super().__init__()
        self.depth, self.parts, self.h1, self.in_h1, self.mails = 0, [], None, False, []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1
        if tag == "h1" and self.h1 is None:
            self.in_h1, self.h1 = True, ""
        if tag == "a":
            href = dict(attrs).get("href") or ""
            if href.startswith("mailto:"):
                self.mails.append(href[7:].strip())

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.depth:
            self.depth -= 1
        if tag == "h1":
            self.in_h1 = False

    def handle_data(self, data):
        if not self.depth:
            self.parts.append(data)
            if self.in_h1:
                self.h1 += data


# On aui.ma the labels are written right before their value: "OfficeBuilding 11, Office No. 111"
LABELS = [("school", r"School(?=\S)"), ("status", r"Status(?=\S)"), ("hours", r"Office hours(?=\S)"),
          ("office", r"Office(?= ?(?:Building|Bldg|bldg|building|B\d|\d|Room|room|BLDG|Bld))"),
          ("ext", r"Extension(?=\S)")]


def read_profile(url):
    page = PageText()
    page.feed(get(url))
    name = re.sub(r"\s+", " ", page.h1 or "").strip()
    text = re.sub(r"\s+", " ", "".join(page.parts))
    start = text.find(name)
    t = text[start + len(name): start + len(name) + 700].strip() if start >= 0 else ""
    # The biography starts right after the last label; it usually begins with the person's name, "Dr." or "Education".
    words = [re.escape(w) for w in re.sub(r"^Dr\.\s*", "", name).split() if len(w) > 2]
    bio_start = re.compile(r"\s(?:More faculty|Education|Courses Taught|Research Areas|Dr\.|Prof\.|I am |"
                           + "|".join(words) + ")")
    found = []
    for key, pattern in LABELS:
        m = re.search(pattern, t)
        if m:
            found.append((m.start(), key, len(m.group(0))))
    found = sorted(f for f in found if not (f[1] == "office" and any(g[1] == "hours" and g[0] == f[0] for g in found)))
    result = {"name": name, "mail": (page.mails[0] if page.mails else "").replace("%20", "").strip(),
              "title": t[:found[0][0]].strip() if found else "", "url": url}
    for j, (pos, key, length) in enumerate(found):
        value = t[pos + length: found[j + 1][0] if j + 1 < len(found) else None]
        if key == "ext":
            m = re.match(r"\s*\(?\+?212\)?\s*[\d\s-]{6,}\d|\s*\d[\d\s-]{2,}\d", value)
            value = m.group(0) if m else ""
        elif j + 1 == len(found):
            cut = bio_start.search(value)
            value = value[:cut.start()] if cut else value
        result[key] = value.strip()
    return result


def building_of(office):
    """'Building 11, Office No. 111' -> 'Building 11';  'B6, R4' -> 'Building 6';  '8B 207' -> 'Building 8B'."""
    o = office.strip()
    m = (re.search(r"(?:building|bldg|bld|b)\.?\s*:?\s*0*(\d{1,2})\s*([ab])?\b", o, re.I)
         or re.match(r"0*(\d{1,2})\s*([ab])?\b(?=[\s,/-]+\w)", o, re.I))
    return f"Building {int(m.group(1))}{(m.group(2) or '').upper()}" if m else ""


def tokens(name):
    """Name -> set of simple lowercase words without accents, to compare names written differently."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return {w for w in re.findall(r"[a-z]+", plain) if w not in {"dr", "prof", "pr"} and len(w) > 1}


def same_person(a, b):
    ta, tb = tokens(a), tokens(b)
    return len(ta & tb) >= 2


def main():
    listing = get("https://aui.ma/faculty")
    urls = sorted({u.split("?")[0] for u in re.findall(r'https://aui\.ma/teacher-bio/[^"\'\s<>]+', listing)})
    print(f"Reading {len(urls)} faculty pages from aui.ma ...")
    with ThreadPoolExecutor(6) as pool:
        profiles = list(pool.map(read_profile, urls))

    rows = list(csv.DictReader(open(OFFICES, encoding="utf-8")))
    columns = list(rows[0].keys())
    others = [r for r in rows if r["type"] != "professor"]
    old_profs = [r for r in rows if r["type"] == "professor"]

    new_profs = []
    for p in profiles:
        old = next((r for r in old_profs if same_person(r["name"], p["name"])), None)
        building, room, hours = building_of(p.get("office", "")), p.get("office", ""), p.get("hours", "")
        if not room and old and old["building"]:          # keep the office we already had (Outlook signature)
            building, room, hours = old["building"], old["room"], old["hours"] or hours
        title = p["title"] or "Faculty member"
        school = p.get("school", "")
        new_profs.append({
            "name": p["name"], "type": "professor", "building": building, "room": room,
            "email": p["mail"], "phone": p.get("ext", ""),
            "handles": f"{title}, {school}." if school else f"{title}.",
            "hours": hours, "website": p["url"],
            "notes": "From AUI's official faculty page (aui.ma)." + ("" if room else " Office not listed."),
        })
        if old:
            old_profs.remove(old)

    kept = old_profs  # professors we had that are not on aui.ma
    with open(OFFICES, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(others + new_profs + kept)
    print(f"Saved: {len(new_profs)} professors from aui.ma "
          f"({sum(1 for r in new_profs if r['building'])} with a building), "
          f"{len(kept)} other professors kept, {len(others)} offices/services unchanged.")


if __name__ == "__main__":
    main()
