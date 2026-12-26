#!/usr/bin/env python3
"""Build the three pieces from one Markdown source each: PDF (Typst) and Word.

The PDF is the piece. The Word file carries the same text, tables and native
equations in the same layout, for pasting into a conference template; its page
breaks are not controlled here.

Run:    python3 research/article/geomorphometry-2027/build.py
Needs:  pandoc >= 3.1; Python packages typst, python-docx; the TeX Gyre Termes
        fonts (Debian: fonts-texgyre, fonts-texgyre-math). Figures come from
        make_figures.py; the layout of the PDF is in template.typ.
Output: gm27-*.pdf and gm27-*.docx beside the sources. The build fails if a PDF
        is not exactly two pages.
"""
from __future__ import annotations

import copy
import os
import re
import subprocess
import sys
import tempfile

import typst
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "Times New Roman"
COL = 83.5                                                  # column width, mm
TABLES = {                                                  # column widths, mm
    "gm27-1-closed-form": [[17, 9, 19.5, 27, 11]],
    "gm27-2-planning": [[29.5, 9.5, 9, 17.5, 18], [21.5, 20, 21, 21], [25, 17, 15.5, 26]],
    "gm27-3-grid": [[31.5, 13, 13, 13, 13], [38.5, 22.5, 22.5]],
}


def source(name: str) -> str:
    """The Markdown, with numbers tied to their units by no-break spaces."""
    with open(os.path.join(HERE, name + ".md"), encoding="utf-8") as fh:
        text = fh.read()
    text = re.sub(r"(?<=\d) (?=(?:m|km|m/km|km/h|rides|points)\b)", "\u00a0", text)
    text = re.sub(r"(?<=\d\$) (?=(?:m|km|m/km|km/h)\b)", "\u00a0", text)
    return re.sub(r"\b(Fig\.|Table|part|Part|cost|Cost) (?=[\dGN]\w?\b)", "\\1\u00a0", text)


def reference(path: str) -> None:
    raw = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"],
                         check=True, capture_output=True).stdout
    with open(path, "wb") as fh:
        fh.write(raw)
    d = Document(path)
    st = d.styles

    def style(name, size, bold=None, italic=None, align=AL.JUSTIFY, before=0.0, after=0.0,
              indent=0.0, hang=0.0, line=1.0, keep=False):
        try:
            s = st[name]
        except KeyError:
            s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = st["Normal"]
        f, p = s.font, s.paragraph_format
        f.name, f.size, f.color.rgb = FONT, Pt(size), RGBColor(0, 0, 0)
        rf = s.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(rf.attrib):
            if a.endswith("Theme"):
                del rf.attrib[a]
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), FONT)
        if bold is not None:
            f.bold = bold
        if italic is not None:
            f.italic = italic
        p.alignment, p.line_spacing, p.keep_with_next = align, line, keep
        p.space_before, p.space_after = Pt(before), Pt(after)
        p.left_indent, p.first_line_indent = Mm(hang), Mm(indent - hang)
        p.widow_control = True

    style("Normal", 10)
    style("Title", 16, bold=True, align=AL.LEFT, after=4)
    style("Author", 10.5, align=AL.LEFT)
    style("Affiliation", 9.5, italic=True, align=AL.LEFT, after=8)
    style("Body Text", 10, indent=3.5)
    style("First Paragraph", 10)
    style("Compact", 8.5, align=AL.LEFT)
    style("Heading 1", 10.5, bold=True, align=AL.LEFT, before=7, after=2.5, keep=True)
    style("Table Caption", 8.5, italic=False, align=AL.LEFT, before=5, after=2, keep=True)
    style("Image Caption", 8.5, italic=False, align=AL.LEFT, before=1, after=5)
    style("Captioned Figure", 10, align=AL.CENTER, before=4, keep=True)
    style("Small", 8.5, before=5)
    style("Reference", 8.5, align=AL.LEFT, hang=5)
    d.save(path)


def columns(sect, n: int, continuous: bool) -> None:
    for old in sect.findall(qn("w:cols")):
        sect.remove(old)
    c = OxmlElement("w:cols")
    c.set(qn("w:num"), str(n))
    c.set(qn("w:space"), str(round(7 / 25.4 * 1440)))
    sect.append(c)
    if continuous:
        for old in sect.findall(qn("w:type")):
            sect.remove(old)
        t = OxmlElement("w:type")
        t.set(qn("w:val"), "continuous")
        sect.insert(0, t)


def edge(parent, name: str, size: int) -> None:
    e = OxmlElement(f"w:{name}")
    for k, v in (("val", "single" if size else "nil"), ("sz", str(size)), ("space", "0"), ("color", "000000")):
        e.set(qn(f"w:{k}"), v)
    parent.append(e)


def table(t, widths: list[float]) -> None:
    t.autofit = False
    pr = t._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout", "w:tblBorders", "w:tblCellMar", "w:tblStyle"):
        for old in pr.findall(qn(tag)):
            pr.remove(old)
    w = OxmlElement("w:tblW")
    w.set(qn("w:type"), "dxa"), w.set(qn("w:w"), str(round(sum(widths) / 25.4 * 1440)))
    pr.append(w)
    b = OxmlElement("w:tblBorders")
    edge(b, "top", 8), edge(b, "bottom", 8)
    pr.append(b)
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    pr.append(lay)
    m = OxmlElement("w:tblCellMar")
    for side, v in (("left", 0), ("right", 60)):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:w"), str(v)), e.set(qn("w:type"), "dxa")
        m.append(e)
    pr.append(m)
    for g, mm in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        g.set(qn("w:w"), str(round(mm / 25.4 * 1440)))
    for i, row in enumerate(t.rows):
        cells = list(row.cells)
        span = i > 0 and cells[0].text and not any(c.text for c in cells[1:])
        for c, mm in zip(cells, widths):
            c.width = Mm(mm)
            for p in c.paragraphs:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.keep_with_next = i < len(t.rows) - 1
                if i == 0:
                    for r in p.runs:
                        r.bold = True
            if i == 0 or (span and i > 1):
                tb = OxmlElement("w:tcBorders")
                edge(tb, "bottom" if i == 0 else "top", 4)
                c._tc.get_or_add_tcPr().append(tb)
        if span:
            for c in cells[1:]:
                for p in c.paragraphs[1:]:
                    p._p.getparent().remove(p._p)
            cells[0].merge(cells[-1])
            for p in cells[0].paragraphs[1:]:
                p._p.getparent().remove(p._p)


def finish(path: str, name: str, affiliation: str) -> None:
    d = Document(path)
    author = next(p for p in d.paragraphs if p.style.name == "Author")
    aff = copy.deepcopy(author._p)
    author._p.addnext(aff)
    p = next(q for q in d.paragraphs if q._p is aff)
    p.style = d.styles["Affiliation"]
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)
    p.runs[0].text = affiliation

    body = d.sections[-1]._sectPr
    s = d.sections[-1]
    s.page_width, s.page_height = Mm(210), Mm(297)
    s.left_margin = s.right_margin = Mm(18)
    s.top_margin, s.bottom_margin = Mm(18), Mm(18)
    s.header_distance = s.footer_distance = Mm(9)
    head = copy.deepcopy(body)
    columns(head, 1, False)
    columns(body, 2, True)
    p._p.get_or_add_pPr().append(head)

    for t, w in zip(d.tables, TABLES[name]):
        table(t, w)
    for shape in d.inline_shapes:
        shape.height = round(shape.height * Mm(COL) / shape.width)
        shape.width = Mm(COL)
    d.core_properties.author = "Danilo Lessa Bernardineli"
    d.save(path)


def pdf(name: str, meta: dict[str, str]) -> int:
    """Markdown -> Typst (pandoc) -> PDF. Returns the number of pages."""
    t = subprocess.run(["pandoc", "-f", "markdown", "-t", "typst"], input=source(name),
                       check=True, capture_output=True, text=True).stdout
    t = re.sub(r"^(=+ .*)\n<[^>\n]*>$", r"\1", t, flags=re.M)              # heading labels
    t = re.sub(r"(\$[a-z.]+ (?:eq|=) [\d.]+\$(?:\u00a0(?:m/km|km/h|km|m)\b)?)", r"#box[\1]", t)   # no break at "="
    t = re.sub(r"\s*quad lr\(\((\d+)\)\) \$$", " $", t, flags=re.M)         # numbers: Typst's own
    t = t.replace('#image("', '#image(width: 100%, "')
    widths = iter(TABLES[name])

    def one_table(m: re.Match) -> str:
        w = next(widths)
        cells = re.sub(r"\[(#emph\[[^\n]*\])\],\n" + r"\s*\[\],\n" * (len(w) - 2) + r"\s*\[\],",
                       rf"table.hline(stroke: 0.4pt), table.cell(colspan: {len(w)})[\1],", m[2])
        head, rest = cells.split("\n", 1)
        head = re.sub(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]", r"[#strong[\1]]", head)
        if not rest.lstrip().startswith("table.hline"):
            head += "\n  table.hline(stroke: 0.4pt),"
        return (f"#tab([{m[3]}], columns: ({', '.join(f'{x}mm' for x in w)}), align: {m[1]},\n"
                f"{head}\n{rest})")

    t = re.sub(r"#align\(center\)\[#table\(\n  columns: \d+,\n  align: \(col, row\) => (\([^)]*\))"
               r"\.at\(col\),\n  inset: 6pt,\n(.*?)\n\)\n#align\(center, \[(.*?)\]\)\n\]", one_table, t, flags=re.S)
    t = re.sub(r"^(#strong\[Data and code\.\].*?)\n\n", r"#small[\1]\n\n", t, flags=re.S | re.M)
    body, tail = t.split("= References\n", 1)
    quoted = ", ".join(f'{k}: "{v}"' for k, v in meta.items())
    src = os.path.join(HERE, f".{name}.typ")
    with open(src, "w", encoding="utf-8") as fh:
        fh.write(f'#import "template.typ": *\n#show: piece.with({quoted})\n\n{body}= References\n#refs[{tail}]\n')
    out = os.path.join(HERE, name + ".pdf")
    try:
        typst.compile(src, output=out)
    finally:
        if "--keep" not in sys.argv:
            os.remove(src)
    with open(out, "rb") as fh:
        return len(re.findall(rb"/Type\s*/Page\b", fh.read()))


def word(name: str, meta: dict[str, str], ref: str) -> None:
    out = os.path.join(HERE, name + ".docx")
    subprocess.run(["pandoc", "-f", "markdown-auto_identifiers", "-o", out, "--reference-doc", ref,
                    "--resource-path", HERE], input=source(name), text=True, check=True)
    finish(out, name, meta["affiliation"])


def main() -> None:
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        ref = os.path.join(tmp, "reference.docx")
        reference(ref)
        for name in sorted(TABLES):
            meta = dict(re.findall(r'^(title|author|affiliation): "(.*)"$', source(name), re.M))
            word(name, meta, ref)
            n = pdf(name, meta)
            bad += n != 2
            print(f"  {name}: {n} pages" + ("" if n == 2 else "   <- MUST BE 2"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
