"""Reconstruit dist/english-champion.html (fichier unique) depuis src/app.html + src/assets/*.webp.
Usage : python build.py"""
import base64, pathlib
root = pathlib.Path(__file__).resolve().parent
src = (root / "src" / "app.html").read_text(encoding="utf-8")
imgs = sorted((root / "src" / "assets").glob("*.webp"))
ph = "const PH={" + ",".join(f'{p.stem}:"data:image/webp;base64,{base64.b64encode(p.read_bytes()).decode()}"' for p in imgs) + "};\n"
assert "/*__PH_ASSETS__*/" in src, "marqueur /*__PH_ASSETS__*/ introuvable dans src/app.html"
out = src.replace("/*__PH_ASSETS__*/\n", ph, 1)
(root / "dist").mkdir(exist_ok=True)
(root / "dist" / "english-champion.html").write_text(out, encoding="utf-8")
print(f"OK : {len(imgs)} images intégrées, {len(out)/1048576:.2f} Mo -> dist/english-champion.html")
