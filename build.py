"""Builds index.html from src/template.html and the data files in src/.

Usage: python3 build.py
"""
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"

HEAD = """<!doctype html>
<html lang="el">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="Presidential Group: τέσσερα καταλύματα σε Λήμνο και Λέσβο, στο Βόρειο Αιγαίο.">
<style>html,body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>
</head>
<body>
"""

def main():
    page = (SRC / "template.html").read_text(encoding="utf-8")
    page = (page.replace("__ASSETS__", (SRC / "assets.json").read_text(encoding="utf-8"))
                .replace("__ISLANDS__", (SRC / "islands.json").read_text(encoding="utf-8"))
                .replace("__HF__", (SRC / "map-textures.json").read_text(encoding="utf-8"))
                .replace("__MAPV__", "B"))
    (ROOT / "index.html").write_text(HEAD + page + "\n</body>\n</html>\n", encoding="utf-8")
    print("index.html written")

if __name__ == "__main__":
    main()
