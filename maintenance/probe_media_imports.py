"""Linux-only diagnostic for a fresh, isolated, verified wheel environment."""
from io import BytesIO
from pathlib import Path
import sys


def check():
    if sys.platform != "linux":
        raise RuntimeError("requires Linux process maps")
    imports = set()

    def observe(event, args):
        if event == "import":
            imports.add(args[0])

    sys.addaudithook(observe)
    from PIL import Image

    for fmt in ("PNG", "JPEG", "GIF", "TIFF", "WEBP"):
        data = BytesIO()
        Image.new("RGB", (16, 16), "green").save(data, format=fmt)
        data.seek(0)
        with Image.open(data) as image:
            image.load()
            if image.size != (16, 16) or image.format != fmt:
                raise ValueError("unexpected image result")
        modules = imports.union(sys.modules)
        if any(m.split(".")[0] in {"brotli", "brotlicffi", "_brotli"}
               or m in {"PIL.ImageMath", "PIL._imagingmath"} for m in modules):
            raise RuntimeError(f"review restricted imports after {fmt}")
        maps = Path("/proc/self/maps").read_text().lower()
        if "brotli" in maps or "_imagingmath" in maps:
            raise RuntimeError(f"review native mappings after {fmt}")
        print(fmt, "round trip and mapping sample passed")


if __name__ == "__main__":
    check()
