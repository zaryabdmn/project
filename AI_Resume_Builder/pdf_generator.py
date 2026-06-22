from io import BytesIO


def _escape_pdf_text(value):
    value = str(value or "")
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _wrap(text, max_chars=88):
    words = str(text or "").replace("\r", "").split()
    lines = []
    current = ""
    for word in words:
        if len(current) + len(word) + 1 > max_chars:
            lines.append(current)
            current = word
        else:
            current = f"{current} {word}".strip()
    if current:
        lines.append(current)
    return lines or [""]


def _section(lines, title, value):
    if not str(value or "").strip():
        return
    lines.append(("heading", title))
    for paragraph in str(value).splitlines():
        wrapped = _wrap(paragraph, 92)
        for line in wrapped:
            lines.append(("body", line))
    lines.append(("space", ""))


def build_pdf(resume):
    lines = []
    lines.append(("title", resume.get("full_name", "Resume")))
    contact = " | ".join(
        part
        for part in [
            resume.get("email"),
            resume.get("phone"),
            resume.get("address"),
            resume.get("linkedin"),
            resume.get("portfolio"),
        ]
        if part
    )
    lines.append(("contact", contact))
    lines.append(("space", ""))
    _section(lines, "Career Objective", resume.get("career_objective"))
    _section(lines, "Education", resume.get("education"))
    _section(lines, "Experience", resume.get("experience"))
    _section(lines, "Projects", resume.get("projects"))
    _section(lines, "Skills", resume.get("skills"))
    _section(lines, "Certifications", resume.get("certifications"))
    _section(lines, "Languages", resume.get("languages"))
    _section(lines, "Interests", resume.get("interests"))

    pages = []
    page = []
    y = 780
    for kind, text in lines:
        size = 11
        leading = 16
        font = "F1"
        if kind == "title":
            size = 22
            leading = 28
            font = "F2"
        elif kind == "heading":
            size = 14
            leading = 22
            font = "F2"
        elif kind == "contact":
            size = 9
            leading = 18
        elif kind == "space":
            leading = 10
        if y < 60:
            pages.append(page)
            page = []
            y = 780
        if kind != "space":
            page.append((font, size, 50, y, text))
        y -= leading
    if page:
        pages.append(page)

    objects = []
    objects.append("<< /Type /Catalog /Pages 2 0 R >>")
    page_refs = []
    for index in range(len(pages)):
        page_obj_num = 3 + index * 2
        page_refs.append(f"{page_obj_num} 0 R")
    objects.append(f"<< /Type /Pages /Kids [{' '.join(page_refs)}] /Count {len(pages)} >>")

    for page_lines in pages:
        content_parts = ["BT"]
        for font, size, x, y, text in page_lines:
            content_parts.append(f"/{font} {size} Tf")
            content_parts.append(f"1 0 0 1 {x} {y} Tm")
            content_parts.append(f"({_escape_pdf_text(text)}) Tj")
        content_parts.append("ET")
        content = "\n".join(content_parts)
        content_obj_num = len(objects) + 2
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> "
            f"/F2 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> >> >> "
            f"/Contents {content_obj_num} 0 R >>"
        )
        objects.append(f"<< /Length {len(content.encode('latin-1', 'replace'))} >>\nstream\n{content}\nendstream")

    buffer = BytesIO()
    buffer.write(b"%PDF-1.4\n")
    offsets = [0]
    for obj_num, obj in enumerate(objects, start=1):
        offsets.append(buffer.tell())
        buffer.write(f"{obj_num} 0 obj\n{obj}\nendobj\n".encode("latin-1", "replace"))
    xref = buffer.tell()
    buffer.write(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    buffer.write(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        buffer.write(f"{offset:010d} 00000 n \n".encode("ascii"))
    buffer.write(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode("ascii")
    )
    buffer.seek(0)
    return buffer
