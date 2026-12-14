"""Static checks for ordinary text shapes in trusted PPTX files."""
from zipfile import ZipFile

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from .review import issue, number


def text_shapes(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from text_shapes(shape.shapes)
        elif shape.has_text_frame:
            yield shape


def review_deck(path, min_pt, max_chars):
    number(min_pt, positive=True)
    number(max_chars, positive=True)
    with ZipFile(path) as archive:
        members = archive.infolist()
        if len(members) > 5000 or sum(m.file_size for m in members) > 100_000_000:
            raise ValueError("PPTX exceeds archive limits")
    slides = Presentation(str(path)).slides
    if not slides:
        raise ValueError("presentation has no slides")
    rows = []
    for page, slide in enumerate(slides, 1):
        issues = []
        chars = inherited = 0
        for shape in text_shapes(slide.shapes):
            chars += sum(not ch.isspace() for ch in shape.text)
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    if not run.text.strip():
                        continue
                    size = run.font.size
                    if size is None:
                        inherited += 1
                    elif size.pt < min_pt:
                        issues.append(dict(issue("min_pt", min_pt, size.pt), shape_id=shape.shape_id))
        if chars > max_chars:
            issues.append(issue("max_chars", max_chars, chars))
        if chars == 0:
            issues.append(issue("text_review", "check slide visually", "no shape text"))
        rows.append(dict(slide=page, characters=chars, unknown_size_runs=inherited, issues=issues))
    return rows
