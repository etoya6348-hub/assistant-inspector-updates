# Usage: python3 build_docx.py OUT.docx file1.md file2.md ...
import sys, re, subprocess, tempfile, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
out, files = sys.argv[1], sys.argv[2:]
md = "\n\n".join(open(f, encoding="utf-8").read() for f in files)
md = re.sub(r"\n(\*\*(Мусиқа|Асосий мағз):\*\*)", r"\n\n\1", md)
tmp = tempfile.mkdtemp()
subprocess.run(["pandoc", "-f", "markdown", "-o", f"{tmp}/raw.docx"], input=md.encode(), check=True)
d = Document(f"{tmp}/raw.docx")
for s in d.sections:
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = Cm(29.7), Cm(21)
    s.left_margin = s.right_margin = Cm(1.8); s.top_margin = s.bottom_margin = Cm(1.5)
sty = {st.name: st for st in d.styles}
for n in ("Normal", "Body Text", "First Paragraph", "Compact"):
    if n in sty: sty[n].font.name = "Arial"; sty[n].font.size = Pt(10.5)
for name, size in [("Heading 1", 18), ("Heading 2", 13), ("Heading 3", 12)]:
    if name in sty:
        st = sty[name]; st.font.size = Pt(size); st.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F); st.font.name = "Arial"
W4 = [1.0, 2.0, 11.6, 11.5]; W3 = [9.0, 2.5, 14.6]
for t in d.tables:
    t.autofit = False
    pr = t._tbl.tblPr
    for old in pr.findall(qn("w:tblW")): pr.remove(old)
    tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(26.1 / 2.54 * 1440))); tw.set(qn("w:type"), "dxa"); pr.append(tw)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); pr.append(lay)
    b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{e}"); el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "4"); el.set(qn("w:color"), "9AA8B8"); b.append(el)
    pr.append(b)
    ncol = len(t.columns)
    widths = W4 if ncol == 4 else W3 if ncol == 3 else [26.1 / ncol] * ncol
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths): gc.set(qn("w:w"), str(int(w / 2.54 * 1440)))
    for ri, row in enumerate(t.rows):
        for ci, cell in enumerate(row.cells):
            cell.width = Cm(widths[ci])
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10); r.font.name = "Arial"
                    if ri == 0: r.bold = True
            if ri == 0:
                sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "DCE6F2"); cell._tc.get_or_add_tcPr().append(sh)
d.save(out)
print("saved", out, len(d.tables), "tables")
