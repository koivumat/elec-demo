"""Slides and paper: every macro they use is defined; references are complete."""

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
            "quad", "qquad", "times", "checkmark", "frac", "bfseries", "in",
            # paper
            "maketitle", "noindent", "section", "label", "ref", "citep", "citet",
            "caption", "captionsetup", "emph", "texttt", "align", "appendix",
            "sloppy", "url", "geometry", "mathrm", "cdot", "eg", "tau",
            # watermark
            "AddToShipoutPictureBG", "AtPageCenter", "makebox",
            "rotatebox", "resizebox", "paperwidth", "color", "sffamily", "Huge"}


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


def test_every_macro_in_the_paper_is_defined():
    paper = (ROOT / "paper" / "paper.tex").read_text(encoding="utf-8")
    defined = set()
    for name in ("07_numbers.tex", "08_numbers.tex"):
        text = (ROOT / "results" / name).read_text(encoding="utf-8")
        defined |= set(re.findall(r"\\newcommand\{\\(\w+)\}", text))
    defined |= set(re.findall(r"\\newcommand\{\\(\w+)\}", paper))
    used = set(re.findall(r"\\([A-Za-z]+)", paper))
    unknown = used - defined - BUILT_IN
    assert not unknown, f"undefined macros in the paper: {sorted(unknown)}"


def test_every_citation_has_a_reference_and_every_reference_is_cited():
    import pandas as pd
    keys = set(pd.read_csv(ROOT / "data" / "external" / "references.csv")["key"])
    texts = [(ROOT / "paper" / "paper.tex").read_text(encoding="utf-8")]
    texts += [p.read_text(encoding="utf-8") for p in (ROOT / "results").glob("08_tab_*.tex")]
    cited = set()
    for text in texts:
        for group in re.findall(r"\\cite[pt]?\{([^}]*)\}", text):
            cited |= {k.strip() for k in group.split(",")}
    assert cited <= keys, f"cited but not in references.csv: {sorted(cited - keys)}"
    assert keys <= cited, f"in references.csv but never cited: {sorted(keys - cited)}"


def test_references_say_how_they_were_checked():
    import pandas as pd
    refs = pd.read_csv(ROOT / "data" / "external" / "references.csv")
    assert set(refs["verified"]) <= {"yes", "partly", "no"}
    assert refs["checked_against"].str.startswith("https://").all()
    assert refs.loc[refs["verified"] != "yes", "note"].notna().all()
