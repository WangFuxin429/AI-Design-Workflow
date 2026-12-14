"""Create synthetic test fixtures locally in a fresh directory."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches, Pt


def generate(target):
    target.mkdir(parents=True, exist_ok=False)
    images = target / "images"
    images.mkdir()
    for filename, size, bg in [
        ("tile.png", (800, 800), "#FF9955"),
        ("cutout.png", (800, 600), (0, 0, 0, 0)),
    ]:
        image = Image.new("RGBA", size, bg)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((260, 100, 540, 500), 50, fill="#0D3541")
        draw.ellipse((340, 240, 460, 360), fill="#FFFFFF")
        image.save(images / filename)
    deck = Presentation()
    for title, text, size in [
        ("Decision: compare two crops", "Compare both at the same thumbnail size.", 24),
        ("Next step", "Choose a crop before export.", 12),
    ]:
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        for y, line, pt in [(1, title, 36), (2.5, text, size)]:
            shape = slide.shapes.add_textbox(Inches(1), Inches(y), Inches(8), Inches(1))
            run = shape.text_frame.paragraphs[0].add_run()
            run.text = line
            run.font.size = Pt(pt)
    deck.save(target / "review.pptx")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="new directory")
    generate(parser.parse_args().target)
