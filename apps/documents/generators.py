"""
Генераторы документов: DOCX и PDF.
Использует python-docx и ReportLab.
"""
import io
import re
import logging
from pathlib import Path
from django.conf import settings

logger = logging.getLogger('apps.documents')

# ── Sign-block keyword detection (shared between DOCX & PDF) ──────
_SIGN_RE = re.compile(
    r'ПРОДАВЕЦ:|ПОКУПАТЕЛЬ:|SOTUVCHI:|XARIDOR:|'
    r'ЗАЙМОДАВЕЦ:|ЗАЁМЩИК:|ISH BERUVCHI:|XODIM:|'
    r'АРЕНДОДАТЕЛЬ:|АРЕНДАТОР:|IJARA BERUVCHI:|IJARADOR:|'
    r'ЗАКАЗЧИК:|ИСПОЛНИТЕЛЬ:|BUYURTMACHI:|IJROCHI:|'
    r'QARZ BERUVCHI:|QARZ OLUVCHI:|РАБОТОДАТЕЛЬ:|РАБОТНИК:|'
    r'ИСТЕЦ:|ОТВЕТЧИК:|DA\'VOGAR:|JAVOBGAR:|'
    r'ДОВЕРИТЕЛЬ:|ПОВЕРЕННЫЙ:|'
    r'ПОЛУЧАТЕЛЬ:|ПЕРЕДАЮЩИЙ:|QABUL QILUVCHI:|'
    r'SOTUVCHI:|XARIDOR:'
)


def _is_sign_block(raw: str) -> bool:
    """True if paragraph is a signature block."""
    return bool(re.search(r'_{3,}', raw) or _SIGN_RE.search(raw))


def _is_section_heading(raw: str) -> bool:
    """True for '1. TEXT' but NOT '1.1. text' or regular body."""
    return bool(re.match(r'^\d+\.\s+\S', raw) and not re.match(r'^\d+\.\d', raw))


class DocxGenerator:
    """Генерирует Word документы из шаблонов."""

    @staticmethod
    def generate_from_template_file(template_path: str, field_values: dict) -> bytes:
        """
        Заполняет профессиональный .docx шаблон через docxtpl (Jinja2-плейсхолдеры {{ field }}).
        Сохраняет все стили, шрифты, поля и форматирование оригинального Word-файла.
        """
        from docxtpl import DocxTemplate

        tpl = DocxTemplate(template_path)
        context = {
            key: (str(val) if val else '________________')
            for key, val in field_values.items()
        }
        tpl.render(context)
        buf = io.BytesIO()
        tpl.save(buf)
        return buf.getvalue()

    @staticmethod
    def generate_from_ai_text(ai_text: str, title: str) -> bytes:
        """
        Создаёт DOCX из заполненного текста документа.
        Обрабатывает параграфы: заголовок, дата/город, разделы, подписи, тело.
        """
        from docx import Document
        from docx.shared import Pt, Cm
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement

        doc = Document()

        for section in doc.sections:
            section.left_margin   = Cm(3.0)
            section.right_margin  = Cm(1.5)
            section.top_margin    = Cm(2.0)
            section.bottom_margin = Cm(2.0)

        normal = doc.styles['Normal']
        normal.font.name = 'Times New Roman'
        normal.font.size = Pt(12)

        def add_para(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False,
                     size=12, space_before=0, space_after=6, indent_first=False):
            p = doc.add_paragraph()
            p.alignment = align
            p.paragraph_format.space_before = Pt(space_before)
            p.paragraph_format.space_after  = Pt(space_after)
            p.paragraph_format.line_spacing = Pt(14)
            if indent_first:
                p.paragraph_format.first_line_indent = Cm(1.0)
            run = p.add_run(text)
            run.bold = bold
            run.font.name = 'Times New Roman'
            run.font.size = Pt(size)
            return p

        def add_sign_table(lines):
            """Add a 2-column borderless table for signature blocks."""
            p_space = doc.add_paragraph()
            p_space.paragraph_format.space_before = Pt(10)
            p_space.paragraph_format.space_after  = Pt(0)

            rows_l, rows_r = [], []
            for line in lines:
                if re.search(r'\s{3,}', line):
                    parts = re.split(r'\s{3,}', line, 1)
                    rows_l.append(parts[0].strip())
                    rows_r.append(parts[1].strip() if len(parts) > 1 else '')
                else:
                    rows_l.append(line.strip())
                    rows_r.append('')

            table = doc.add_table(rows=max(len(rows_l), 1), cols=2)
            table.style = 'Table Grid'
            # Remove borders
            tbl = table._tbl
            tblPr = tbl.tblPr
            tblBorders = OxmlElement('w:tblBorders')
            for border_name in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
                b = OxmlElement(f'w:{border_name}')
                b.set(qn('w:val'), 'none')
                tblBorders.append(b)
            tblPr.append(tblBorders)

            for i, (left, right) in enumerate(zip(rows_l, rows_r)):
                for cell, text in [(table.cell(i, 0), left), (table.cell(i, 1), right)]:
                    p = cell.paragraphs[0]
                    run = p.add_run(text)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after  = Pt(2)
                    p.paragraph_format.line_spacing = Pt(14)

        paragraphs = re.split(r'\n\n+', ai_text.strip())

        for idx, raw in enumerate(paragraphs):
            raw = raw.strip()
            if not raw:
                continue

            lines = raw.split('\n')

            # ── TITLE ──────────────────────────────────────────────
            if idx == 0:
                add_para(raw, align=WD_ALIGN_PARAGRAPH.CENTER,
                         bold=True, size=13, space_before=0, space_after=12)
                continue

            # ── LOCATION / DATE ─────────────────────────────────────
            if idx == 1 and re.search(r'\s{4,}', raw):
                parts = re.split(r'\s{4,}', raw, 1)
                if len(parts) >= 2:
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.space_after = Pt(12)
                    p.paragraph_format.line_spacing = Pt(14)
                    r1 = p.add_run(parts[0].strip())
                    r1.font.name = 'Times New Roman'
                    r1.font.size = Pt(12)
                    # Right-aligned tab at ~15 cm
                    pPr = p._p.get_or_add_pPr()
                    tabs_el = OxmlElement('w:tabs')
                    tab_el = OxmlElement('w:tab')
                    tab_el.set(qn('w:val'), 'right')
                    tab_el.set(qn('w:pos'), '8640')
                    tabs_el.append(tab_el)
                    pPr.append(tabs_el)
                    r2 = p.add_run('\t' + parts[-1].strip())
                    r2.font.name = 'Times New Roman'
                    r2.font.size = Pt(12)
                    continue

            # ── SIGN BLOCK ─────────────────────────────────────────
            if _is_sign_block(raw) or (
                re.search(r'\s{4,}', raw) and idx > 2
                and not re.match(r'^\d+\.', raw)
            ):
                if any(re.search(r'\s{3,}', l) for l in lines):
                    add_sign_table(lines)
                else:
                    for line in lines:
                        if line.strip():
                            add_para(line.strip(), align=WD_ALIGN_PARAGRAPH.LEFT,
                                     size=12, space_before=0, space_after=4)
                continue

            # ── SECTION HEADING (1. WORD but not 1.1.) ─────────────
            if _is_section_heading(raw):
                add_para(raw, align=WD_ALIGN_PARAGRAPH.LEFT,
                         bold=True, size=12, space_before=10, space_after=4)
                continue

            # ── MULTI-LINE HEADER (lawsuits, pretensions) ───────────
            if len(lines) > 1 and idx <= 5:
                for line in lines:
                    if line.strip():
                        add_para(line.strip(), align=WD_ALIGN_PARAGRAPH.LEFT,
                                 bold=False, size=12, space_before=0, space_after=3)
                continue

            # ── BODY ────────────────────────────────────────────────
            body_text = raw.replace('\n', ' ')
            add_para(body_text, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                     bold=False, size=12, space_before=0, space_after=6)

        buffer = io.BytesIO()
        doc.save(buffer)
        return buffer.getvalue()

    @staticmethod
    def generate(template_path: str | None, fields: dict, output_format: str = 'docx') -> bytes:
        """
        Генерирует DOCX документ из файла-шаблона.
        Заменяет {{переменные}} на значения из fields.
        """
        from docx import Document
        from docx.shared import Pt, Cm
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        if template_path and Path(template_path).exists():
            doc = Document(template_path)
            for paragraph in doc.paragraphs:
                for key, value in fields.items():
                    placeholder = f"{{{{{key}}}}}"
                    if placeholder in paragraph.text:
                        for run in paragraph.runs:
                            if placeholder in run.text:
                                run.text = run.text.replace(placeholder, str(value))
        else:
            doc = DocxGenerator._create_base_document(fields)

        buffer = io.BytesIO()
        doc.save(buffer)
        return buffer.getvalue()

    @staticmethod
    def _create_base_document(fields: dict):
        """Запасной метод — простое перечисление полей."""
        from docx import Document
        from docx.shared import Pt, Cm
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        doc = Document()
        for section in doc.sections:
            section.top_margin    = Cm(2)
            section.bottom_margin = Cm(2)
            section.left_margin   = Cm(3)
            section.right_margin  = Cm(1.5)

        title = doc.add_heading('', level=1)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run(fields.get('document_title', 'Юридический документ'))
        run.font.size = Pt(14)
        run.bold = True
        doc.add_paragraph()

        for key, value in fields.items():
            if key != 'document_title':
                p = doc.add_paragraph()
                p.add_run(f"{key}: ").bold = True
                p.add_run(str(value))

        return doc


class PDFGenerator:
    """Генерирует PDF документы из текста."""

    @staticmethod
    def generate_from_ai_text(ai_text: str, title: str) -> bytes:
        """
        Генерирует PDF из заполненного текста юридического документа.
        Обрабатывает параграфы: заголовок, дата/город, разделы, подписи, тело.
        Поддерживает кириллицу через Times New Roman.
        """
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.units import cm, mm
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                         Table, TableStyle)
        from reportlab.lib import colors

        buffer = io.BytesIO()
        doc_obj = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=1.5 * cm,
            leftMargin=3 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        _register_cyrillic_font()

        # ── Styles ─────────────────────────────────────────────────
        title_style = ParagraphStyle(
            'DocTitle', fontName='DocFontBold', fontSize=13,
            alignment=TA_CENTER, spaceAfter=14, spaceBefore=0, leading=18,
        )
        location_l_style = ParagraphStyle(
            'LocLeft', fontName='DocFont', fontSize=11,
            alignment=TA_LEFT, leading=15,
        )
        location_r_style = ParagraphStyle(
            'LocRight', fontName='DocFont', fontSize=11,
            alignment=TA_RIGHT, leading=15,
        )
        section_style = ParagraphStyle(
            'Section', fontName='DocFontBold', fontSize=12,
            alignment=TA_LEFT, spaceAfter=4, spaceBefore=14, leading=16,
        )
        body_style = ParagraphStyle(
            'Body', fontName='DocFont', fontSize=11,
            alignment=TA_JUSTIFY, spaceAfter=6, spaceBefore=0, leading=16,
        )
        sign_style = ParagraphStyle(
            'Sign', fontName='DocFont', fontSize=11,
            alignment=TA_LEFT, spaceAfter=2, spaceBefore=0, leading=14,
        )
        header_style = ParagraphStyle(
            'Header', fontName='DocFont', fontSize=11,
            alignment=TA_LEFT, spaceAfter=3, spaceBefore=0, leading=15,
        )

        def safe(text: str) -> str:
            return (text.replace('&', '&amp;')
                        .replace('<', '&lt;')
                        .replace('>', '&gt;'))

        story = []
        # Available width: A4 width - margins = 21cm - 3cm - 1.5cm = 16.5cm
        avail_w = 16.5 * cm

        paragraphs = re.split(r'\n\n+', ai_text.strip())

        for idx, raw in enumerate(paragraphs):
            raw = raw.strip()
            if not raw:
                continue

            lines = raw.split('\n')

            # ── TITLE (idx == 0) ────────────────────────────────────
            if idx == 0:
                story.append(Paragraph(safe(raw), title_style))
                story.append(Spacer(1, 4 * mm))
                continue

            # ── LOCATION / DATE (idx == 1 with 4+ spaces) ──────────
            if idx == 1 and re.search(r'\s{4,}', raw):
                parts = re.split(r'\s{4,}', raw, 1)
                if len(parts) >= 2:
                    left_p  = Paragraph(safe(parts[0].strip()), location_l_style)
                    right_p = Paragraph(safe(parts[1].strip()), location_r_style)
                    t = Table([[left_p, right_p]],
                              colWidths=[avail_w * 0.5, avail_w * 0.5])
                    t.setStyle(TableStyle([
                        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
                        ('LEFTPADDING',   (0, 0), (-1, -1), 0),
                        ('RIGHTPADDING',  (0, 0), (-1, -1), 0),
                        ('TOPPADDING',    (0, 0), (-1, -1), 0),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
                    ]))
                    story.append(t)
                    story.append(Spacer(1, 8 * mm))
                    continue

            # ── SIGN BLOCK ─────────────────────────────────────────
            is_sign = _is_sign_block(raw) or (
                re.search(r'\s{4,}', raw) and idx > 2
                and not re.match(r'^\d+\.', raw)
            )
            if is_sign:
                has_col = any(re.search(r'\s{3,}', l) for l in lines)
                if has_col:
                    story.append(Spacer(1, 6 * mm))
                    table_data = []
                    for line in lines:
                        if re.search(r'\s{3,}', line):
                            parts = re.split(r'\s{3,}', line, 1)
                            lp = Paragraph(safe(parts[0].strip()), sign_style)
                            rp = Paragraph(safe(parts[1].strip() if len(parts) > 1 else ''),
                                           sign_style)
                        else:
                            lp = Paragraph(safe(line.strip()), sign_style)
                            rp = Paragraph('', sign_style)
                        table_data.append([lp, rp])
                    t = Table(table_data,
                              colWidths=[avail_w * 0.5, avail_w * 0.5])
                    t.setStyle(TableStyle([
                        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
                        ('LEFTPADDING',   (0, 0), (-1, -1), 0),
                        ('RIGHTPADDING',  (0, 0), (-1, -1), 0),
                        ('TOPPADDING',    (0, 0), (-1, -1), 0),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                    ]))
                    story.append(t)
                else:
                    story.append(Spacer(1, 3 * mm))
                    for line in lines:
                        if line.strip():
                            story.append(Paragraph(safe(line.strip()), sign_style))
                continue

            # ── SECTION HEADING (1. WORD but NOT 1.1.) ─────────────
            if _is_section_heading(raw):
                body_text = safe(raw.replace('\n', ' '))
                story.append(Paragraph(body_text, section_style))
                continue

            # ── MULTI-LINE HEADER BLOCK (lawsuits, pretensions) ─────
            if len(lines) > 1 and idx <= 5:
                for line in lines:
                    if line.strip():
                        story.append(Paragraph(safe(line.strip()), header_style))
                continue

            # ── BODY ────────────────────────────────────────────────
            body_text = safe(raw.replace('\n', ' '))
            story.append(Paragraph(body_text, body_style))

        doc_obj.build(story)
        return buffer.getvalue()

    @staticmethod
    def generate_from_fields(title: str, fields: dict) -> bytes:
        """Запасной метод — генерирует PDF из словаря полей."""
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

        buffer = io.BytesIO()
        doc_obj = SimpleDocTemplate(
            buffer, pagesize=A4,
            rightMargin=1.5*cm, leftMargin=3*cm,
            topMargin=2*cm, bottomMargin=2*cm,
        )

        _register_cyrillic_font()

        title_style = ParagraphStyle(
            'Title', fontName='DocFontBold', fontSize=14,
            alignment=TA_CENTER, spaceAfter=20,
        )
        normal_style = ParagraphStyle(
            'Normal', fontName='DocFont', fontSize=11,
            alignment=TA_LEFT, spaceAfter=8,
        )

        def safe(text):
            return text.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

        story = [
            Paragraph(safe(title), title_style),
            Spacer(1, 0.5*cm),
        ]
        for key, value in fields.items():
            if key != 'document_title':
                story.append(Paragraph(
                    f"<b>{safe(key)}:</b> {safe(str(value))}", normal_style
                ))

        doc_obj.build(story)
        return buffer.getvalue()


def _register_cyrillic_font():
    """
    Регистрирует Times New Roman (или Arial) с поддержкой кириллицы для ReportLab.
    Регистрирует обычный (DocFont) и жирный (DocFontBold) варианты.
    """
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    if 'DocFont' in pdfmetrics.getRegisteredFontNames():
        return  # already registered

    # macOS — Times New Roman
    if _try_register_pair(
        '/System/Library/Fonts/Supplemental/Times New Roman.ttf',
        '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf',
    ):
        return

    # macOS — Arial
    if _try_register_pair(
        '/System/Library/Fonts/Supplemental/Arial.ttf',
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
    ):
        return

    # Ubuntu/Debian — DejaVu
    if _try_register_pair(
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    ):
        return

    # Ubuntu — Liberation
    if _try_register_pair(
        '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    ):
        return

    # Windows
    if _try_register_pair(
        'C:/Windows/Fonts/times.ttf',
        'C:/Windows/Fonts/timesbd.ttf',
    ):
        return

    # Last resort: alias Helvetica (no Cyrillic bold but at least it works)
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    pdfmetrics.registerFont(TTFont('DocFont', 'Helvetica'))
    pdfmetrics.registerFont(TTFont('DocFontBold', 'Helvetica-Bold'))
    logger.warning("Системный шрифт с кириллицей не найден, используется Helvetica")


def _try_register_pair(regular_path: str, bold_path: str) -> bool:
    """Try to register regular + bold font pair. Returns True on success."""
    import os
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    if not (os.path.exists(regular_path) and os.path.exists(bold_path)):
        return False
    try:
        pdfmetrics.registerFont(TTFont('DocFont', regular_path))
        pdfmetrics.registerFont(TTFont('DocFontBold', bold_path))
        font_name = Path(regular_path).stem
        logger.debug(f"PDF шрифт зарегистрирован: {font_name}")
        return True
    except Exception as e:
        logger.debug(f"Не удалось зарегистрировать {regular_path}: {e}")
        return False