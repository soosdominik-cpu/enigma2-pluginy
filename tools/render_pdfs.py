#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vykreslí PDF prílohy z úradnej tabule a aktualít obce Chmeľnica na obrázky strán,
aby si ich mohol prijímač Enigma2 zobraziť (prijímač sám PDF vykresliť nevie).

Výstup (adresár OUT):
  index.json            {url_pdf: {"id", "name", "pages", "article", "size"}}
  <id>/1.jpg, 2.jpg ... strany (šírka 1700 px)

Spúšťa sa každú hodinu cez GitHub Actions (.github/workflows/pdf.yml).
"""
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

BASE = "https://www.chmelnica.sk"
LISTS = ["/uradna-tabula/", "/aktuality/", "/zapisnice-a-uznesenia/",
         "/verejny-register-odberatelskych-vztahov/",                      # najnovšie zmluvy, faktúry, objednávky
         "/verejny-register-odberatelskych-vztahov/?s_type=0",              # zmluvy
         "/verejny-register-odberatelskych-vztahov/?s_type=0&documentsPage=2"]
WIDTH = 1600
MAX_PAGES = 40
MAX_BYTES = 40 * 1024 * 1024
UA = "Mozilla/5.0 (GitHub Actions; enigma2-pluginy PDF)"


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            return urllib.request.urlopen(req, timeout=timeout).read()
        except Exception as e:
            if attempt == 2:
                raise
            print("  opakujem (%s)" % e)
            time.sleep(5)


def absolute(href):
    href = html.unescape(href)
    return BASE + href if href.startswith("/") else href


def articles():
    seen = []
    for path in LISTS:
        try:
            page = get(BASE + path).decode("utf-8", "ignore")
        except Exception as e:
            print("zoznam %s: %s" % (path, e))
            continue
        for href in re.findall(r'href="(/article-item-sk/[^"]+|/verejny-register-odberatelskych-vztahov/\d+/)"', page):
            u = absolute(href)
            if u not in seen:
                seen.append(u)
    return seen


def pdf_links(article_url):
    page = get(article_url).decode("utf-8", "ignore")
    out = []
    for href, inner in re.findall(r'<a\s+href="([^"]+\.pdf)"[^>]*>(.*?)</a>', page, re.S | re.I):
        name = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner))).strip()
        u = absolute(href)
        if u not in [x[0] for x in out]:
            out.append((u, name or u.rsplit("/", 1)[-1]))
    return out


def pdf_id(url):
    return hashlib.md5(url.encode("utf-8")).hexdigest()[:12]


def render(pdf_path, outdir):
    os.makedirs(outdir, exist_ok=True)
    info = subprocess.run(["pdfinfo", pdf_path], capture_output=True, text=True).stdout
    m = re.search(r"Pages:\s+(\d+)", info)
    pages = min(int(m.group(1)) if m else 1, MAX_PAGES)
    subprocess.run(["pdftoppm", "-jpeg", "-jpegopt", "quality=75", "-scale-to-x", str(WIDTH), "-scale-to-y", "-1",
                    "-f", "1", "-l", str(pages), pdf_path, os.path.join(outdir, "p")], check=True, timeout=600)
    files = sorted((f for f in os.listdir(outdir) if f.startswith("p-") and f.endswith(".jpg")),
                   key=lambda f: int(re.search(r"(\d+)", f).group(1)))
    for i, f in enumerate(files, 1):
        os.rename(os.path.join(outdir, f), os.path.join(outdir, "%d.jpg" % i))
    return len(files)


def main(out, previous):
    os.makedirs(out, exist_ok=True)
    try:
        old = json.load(open(os.path.join(previous, "index.json"))) if previous else {}
    except Exception:
        old = {}
    index = {}
    arts = articles()
    print("%d článkov" % len(arts))
    for a in arts:
        try:
            links = pdf_links(a)
        except Exception as e:
            print("článok %s: %s" % (a, e))
            continue
        for url, name in links:
            pid = pdf_id(url)
            prev_dir = os.path.join(previous, pid) if previous else None
            if url in old and prev_dir and os.path.isfile(os.path.join(prev_dir, "1.jpg")):
                shutil.copytree(prev_dir, os.path.join(out, pid), dirs_exist_ok=True)
                index[url] = dict(old[url], article=a)
                continue
            print("  vykresľujem %s" % name)
            try:
                data = get(url, 120)
                if len(data) > MAX_BYTES or not data.startswith(b"%PDF"):
                    print("    preskočené (veľkosť alebo nie je PDF)")
                    continue
                with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
                    tmp.write(data)
                    tmp.flush()
                    n = render(tmp.name, os.path.join(out, pid))
                index[url] = {"id": pid, "name": name, "pages": n, "article": a, "size": len(data)}
            except Exception as e:
                print("    chyba: %s" % e)
                shutil.rmtree(os.path.join(out, pid), ignore_errors=True)
    index = dict(sorted(index.items()))
    with open(os.path.join(out, "index.json"), "w") as f:
        json.dump(index, f, ensure_ascii=False, indent=1, sort_keys=True)
    print("hotovo: %d PDF, %d strán" % (len(index), sum(v["pages"] for v in index.values())))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
