from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE


OUT = "/Users/ntakita/Desktop/m1_report/Takita_m1_report/Plastic_Forming/Midterm_Assignment/塑性加工学特論_中間課題_有限要素解析.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=70, start=90, bottom=70, end=90):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_table_borders(table, color="AAB4C3", size="5"):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = qn(f"w:{edge}")
        element = borders.find(tag)
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def set_fixed_table_geometry(table, widths_dxa):
    tbl_pr = table._tbl.tblPr
    layout = tbl_pr.first_child_found_in("w:tblLayout")
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    tbl_w.set(qn("w:w"), str(sum(widths_dxa)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "90")
    tbl_ind.set(qn("w:type"), "dxa")
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            tc_w = cell._tc.get_or_add_tcPr().first_child_found_in("w:tcW")
            tc_w.set(qn("w:w"), str(widths_dxa[idx]))
            tc_w.set(qn("w:type"), "dxa")


def add_text(p, text, bold=False, italic=False, size=9.5, color="20242B"):
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.name = "Yu Mincho"
    r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "游明朝")
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor.from_string(color)
    return r


def body_para(doc, text, after=2.4):
    p = doc.add_paragraph(style="Body")
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_together = False
    add_text(p, text)
    return p


def heading(doc, number, title):
    p = doc.add_paragraph(style="Section Heading")
    p.paragraph_format.keep_with_next = True
    add_text(p, f"{number}　{title}", bold=True, size=11, color="173A5E")
    return p


doc = Document()
section = doc.sections[0]
section.page_width = Mm(210)
section.page_height = Mm(297)
section.top_margin = Mm(16)
section.bottom_margin = Mm(15)
section.left_margin = Mm(18)
section.right_margin = Mm(18)
section.header_distance = Mm(7)
section.footer_distance = Mm(7)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Yu Mincho"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "游明朝")
normal.font.size = Pt(9.5)

body = styles.add_style("Body", WD_STYLE_TYPE.PARAGRAPH)
body.font.name = "Yu Mincho"
body._element.rPr.rFonts.set(qn("w:eastAsia"), "游明朝")
body.font.size = Pt(9.5)
body.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
body.paragraph_format.line_spacing = 1.08
body.paragraph_format.space_before = Pt(0)
body.paragraph_format.space_after = Pt(2.4)

sec_style = styles.add_style("Section Heading", WD_STYLE_TYPE.PARAGRAPH)
sec_style.font.name = "Yu Gothic"
sec_style._element.rPr.rFonts.set(qn("w:eastAsia"), "游ゴシック")
sec_style.font.size = Pt(11)
sec_style.font.bold = True
sec_style.font.color.rgb = RGBColor(23, 58, 94)
sec_style.paragraph_format.space_before = Pt(5)
sec_style.paragraph_format.space_after = Pt(2)

header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
add_text(header, "塑性加工学特論　中間課題", size=8, color="66717E")

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run()
fld_begin = OxmlElement("w:fldChar")
fld_begin.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText")
instr.set(qn("xml:space"), "preserve")
instr.text = " PAGE "
fld_end = OxmlElement("w:fldChar")
fld_end.set(qn("w:fldCharType"), "end")
run._r.extend([fld_begin, instr, fld_end])
run.font.size = Pt(8)
run.font.color.rgb = RGBColor(102, 113, 126)

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(0)
title.paragraph_format.space_after = Pt(1)
add_text(title, "有限要素解析における三つの解法", bold=True, size=16, color="173A5E")
subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.paragraph_format.space_after = Pt(5)
add_text(subtitle, "― 静的陽解法・静的陰解法・動的陽解法の比較と塑性加工への適用 ―", size=10.5, color="4B5968")

heading(doc, "1.", "このテーマを選んだ理由")
body_para(doc, "塑性加工の有限要素解析では、大変形、材料非線形および金型との接触が同時に現れる。講義で扱われたセルフピアスリベット解析ではLS-DYNAの動的陽解法が用いられており、なぜ静的な加工現象に「動的」解法を適用できるのかに関心を持った。そこで、三つの解法の数理的な違いと適用上の向き不向きを整理する。")

heading(doc, "2.", "共通する支配式と「陽・陰」の意味")
body_para(doc, "離散化した有限要素モデルの運動方程式は M ü + C u̇ + f_int(u) = f_ext と書ける。M、C、f_int、f_ext はそれぞれ質量行列、減衰行列、内力および外力である。静的解析では慣性力と減衰力を無視し、f_int(u)=f_ext を満たす変位を求める。陰解法は時刻（または荷重増分）n+1の未知量を含む平衡式を連立方程式として解く。一方、陽解法は時刻nまでの既知量からn+1の状態を直接更新するため、通常は全体系の剛性行列を解く反復を必要としない。")

heading(doc, "3.", "各解法の特徴")
body_para(doc, "静的陰解法では荷重を増分し、各増分でNewton–Raphson法などにより残差 r=f_ext−f_int をゼロに近づける。各増分の計算は重いが、慣性を含まない静的平衡を直接得られ、安定性による厳しい時間刻み制限もない。反面、接触状態の急変、局所座屈、材料軟化などでは収束しにくい。")
body_para(doc, "動的陽解法では、一般に中心差分法を用いて加速度、速度、変位を順次更新する。反復が不要で接触処理や著しい変形に強く、衝突、破壊、高速成形に適する。ただし条件付き安定であり、時間増分は概略 Δt_crit≈L_min/c（最小要素寸法／材料中の波速）以下に制限される。微細要素や高剛性材料があると計算回数が増える。")
body_para(doc, "「静的陽解法」は独立した支配方程式というより、動的陽解法を準静的問題に用いる運用を指すことが多い。加工速度を人工的に高めたり、密度を増すマススケーリングを用いたりして計算時間を短縮する。ただし慣性の影響を混入させてはならず、荷重を滑らかに立ち上げ、運動エネルギーが内部エネルギーに比べて十分小さいこと、反力や変形が振動していないことを確認する必要がある。")

heading(doc, "4.", "比較")
table = doc.add_table(rows=1, cols=4)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.autofit = False
headers = ["項目", "静的陰解法", "静的陽解法\n（準静的陽解法）", "動的陽解法"]
for i, text in enumerate(headers):
    cell = table.rows[0].cells[i]
    set_cell_shading(cell, "DCE7F2")
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    add_text(p, text, bold=True, size=8.2, color="173A5E")
set_repeat_table_header(table.rows[0])
rows = [
    ("求解", "増分ごとに平衡反復", "陽的時間積分で静的応答を近似", "陽的時間積分"),
    ("慣性", "無視", "数値上は含むが影響を抑制", "現象の一部として考慮"),
    ("長所", "静的平衡を直接評価、比較的大きい増分", "接触・大変形に強く、収束反復不要", "衝撃・破壊・複雑接触に強い"),
    ("短所", "強い非線形で収束困難、メモリ負荷大", "小時間刻み、慣性・質量増加の監視が必要", "小時間刻み、静的問題では計算が冗長"),
    ("適する例", "スプリングバック、金型弾性変形、緩やかな構造応答", "圧延、鍛造、板成形、複雑な工具接触", "衝撃成形、切断・破断、セルフピアスリベット"),
]
for vals in rows:
    cells = table.add_row().cells
    for i, text in enumerate(vals):
        cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cells[i])
        p = cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        add_text(p, text, bold=(i == 0), size=7.8, color="20242B")
set_table_borders(table)
set_fixed_table_geometry(table, [1180, 2700, 2740, 2740])

heading(doc, "5.", "塑性加工への適用と使い分け")
body_para(doc, "準静的で接触が比較的単純、かつスプリングバックのように高精度な静的平衡が重要な場合は静的陰解法が有利である。これに対し、鍛造やリベット締結のように接触面が次々と変わり、要素が大きく歪む問題では陽解法の頑健性が有効である。講義例のセルフピアスリベットは、複数板とリベットの塑性変形、貫通、接触の切替えを伴うため、動的陽解法が適している。実加工が低速なら、解析時間を短縮しつつ運動エネルギーを監視して準静的条件を確認する。")
body_para(doc, "実務では単一解法に固定せず、成形工程を陽解法で計算し、その最終状態を陰解法へ引き継いで除荷・スプリングバックを求める方法も合理的である。結局、現象の時間尺度、接触と変形の複雑さ、求める精度、計算資源を考慮して解法を選ぶ必要がある。")

heading(doc, "6.", "参考文献")
refs = [
    "［1］瀧田直樹，「01 塑性加工のシミュレーション」，塑性加工学特論 講義資料，2026．",
    "［2］K. J. Bathe, Finite Element Procedures, 2nd ed., Klaus-Jürgen Bathe, 2014, pp. 768–879.",
    "［3］Dassault Systèmes, “Comparison of implicit and explicit procedures,” Abaqus 2025 Documentation.",
    "［4］Dassault Systèmes, “Quasi-Static Analysis with Abaqus/Explicit” and “Mass Scaling,” Abaqus 2025 Documentation.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Mm(4)
    p.paragraph_format.first_line_indent = Mm(-4)
    p.paragraph_format.space_after = Pt(0.7)
    p.paragraph_format.line_spacing = 1.0
    add_text(p, ref, size=8.2)

doc.core_properties.title = "有限要素解析における三つの解法"
doc.core_properties.subject = "塑性加工学特論 中間課題"
doc.core_properties.author = "Takita Naoki"
doc.core_properties.keywords = "有限要素法, 陽解法, 陰解法, 塑性加工"
doc.save(OUT)
print(OUT)
