"""Inspect and export still images without overwriting files."""
from contextlib import contextmanager
from pathlib import Path

from PIL import Image, ImageOps

FORMATS = {"png": "PNG", "jpg": "JPEG", "webp": "WEBP"}
SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


@contextmanager
def open_still(path):
    with Image.open(path, formats=list(FORMATS.values())) as source:
        if source.width * source.height > 32_000_000:
            raise ValueError("image exceeds 32 megapixels")
        if getattr(source, "n_frames", 1) != 1:
            raise ValueError("multi-frame images are unsupported")
        if source.mode not in {"L", "LA", "P", "RGB", "RGBA", "1"}:
            raise ValueError(f"unsupported color mode: {source.mode}")
        original = source.format
        oriented = ImageOps.exif_transpose(source)
        try:
            yield oriented, original
        finally:
            oriented.close()


def inspect_image(image, fmt):
    alpha = "A" in image.getbands()
    keyed = "transparency" in image.info
    transparent = (alpha or keyed) and image.convert("RGBA").getchannel("A").getextrema()[0] < 255
    return dict(width=image.width, height=image.height, format=fmt, mode=image.mode,
                alpha_channel=alpha, transparency_key=keyed, transparent=transparent)


def export_image(image, dest, fmt, fit, background, info):
    if fmt == "JPEG" and info["transparent"] and not background:
        raise ValueError("transparent JPEG conversion requires --background '#RRGGBB'")
    if image.info.get("icc_profile"):
        raise ValueError("convert embedded profiles to untagged sRGB before export")
    output = image.convert("RGBA" if info["alpha_channel"] or info["transparency_key"] else "RGB")
    if fit:
        output.thumbnail(fit, Image.Resampling.LANCZOS)
    if fmt == "JPEG" and output.mode == "RGBA":
        flat = Image.new("RGB", output.size, background or "white")
        flat.paste(output, mask=output.getchannel("A"))
        output = flat
    output.info.clear()
    options = {"quality": 92} if fmt == "JPEG" else {"lossless": True} if fmt == "WEBP" else {}
    with dest.open("xb") as stream:
        try:
            output.save(stream, format=fmt, **options)
            stream.flush()
        except Exception:
            dest.unlink(missing_ok=True)
            raise
    return {"output": dest.name, "output_size": list(output.size), "output_format": fmt}


def batch(source, *, expect=None, out=None, fmt=None, fit=None, background=None):
    if source.is_symlink():
        raise ValueError("use a real input file or directory")
    if source.is_dir():
        files = sorted(p for p in source.iterdir()
                       if p.suffix.lower() in SUFFIXES and not p.name.startswith("."))
    else:
        files = [source]
    if not files:
        raise ValueError("no supported images")
    if out:
        if out.is_symlink() or out.resolve() == source.resolve():
            raise ValueError("choose a separate output directory")
        out.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in files:
        row = {"file": path.name}
        rows.append(row)
        try:
            if path.is_symlink() or not path.is_file():
                raise ValueError("not a regular file")
            with open_still(path) as (im, original):
                row.update(inspect_image(im, original))
                if expect and im.size != expect:
                    row["issues"] = [{"rule": "size", "expected": list(expect), "actual": list(im.size)}]
                if out:
                    ext = fmt or next(k for k, v in FORMATS.items() if v == original)
                    dest = out / f"{path.name}.{ext}"
                    row.update(export_image(im, dest, FORMATS[ext], fit, background, row))
        except Exception as exc:
            # Pillow decoder errors vary by codec. A bad file must not abort the batch.
            row["error"] = str(exc)
    return rows
