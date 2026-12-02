"""Slides: every number macro the slides use is written by step 07."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILT_IN = {"documentclass", "usepackage", "input", "graphicspath", "definecolor",
            "setbeamercolor", "setbeamerfont", "setbeamertemplate", "newcommand",
            "title", "subtitle", "author", "date", "begin", "end", "titlepage",
            "item", "includegraphics", "textwidth", "toprule", "midrule", "bottomrule",
            "centering", "large", "Large", "small", "scriptsize", "vspace", "hfill",
            "hspace", "textbf", "textcolor", "textbullet", "par", "vfill", "eur",
            "texteuro", "foot", "insertframenumber", "pdfinfoomitdate", "pdftrailerid",
            "pdfsuppressptexinfo", "max", "sum", "big", "text", "eta", "Delta", "le",
            "quad", "qquad", "times", "checkmark", "frac", "bfseries", "in"}


def test_every_macro_on_the_slides_is_defined():
    slides = (ROOT / "slides" / "slides.tex").read_text(encoding="utf-8")
    numbers = (ROOT / "results" / "07_numbers.tex").read_text(encoding="utf-8")
    defined = set(re.findall(r"\\newcommand\{\\(\w+)\}", numbers))
    defined |= set(re.findall(r"\\newcommand\{\\(\w+)\}", slides))
    used = set(re.findall(r"\\([A-Za-z]+)", slides))
    unknown = used - defined - BUILT_IN
    assert not unknown, f"undefined macros on the slides: {sorted(unknown)}"


def test_number_macros_have_plain_names():
    numbers = (ROOT / "results" / "07_numbers.tex").read_text(encoding="utf-8")
    for name in re.findall(r"\\newcommand\{\\([^}]+)\}", numbers):
        assert name.isalpha(), name
