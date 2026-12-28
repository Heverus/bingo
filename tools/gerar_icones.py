#!/usr/bin/env python3
"""Gera os ícones do Bingo da Família em icons/ (bola de bingo com aro dourado)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
PADRAO = RAIZ / "icons"
PADRAO.mkdir(exist_ok=True)

BG = (10, 16, 36)
OURO = (242, 193, 78)
OURO2 = (214, 154, 38)
TINTA = (23, 32, 58)
CREME = (252, 248, 238)

FONTES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def fonte(tam):
    for p in FONTES:
        try:
            return ImageFont.truetype(p, tam)
        except Exception:
            continue
    return ImageFont.load_default()


def desenha(tam, maskable=False):
    S = 4
    W = tam * S
    img = Image.new("RGBA", (W, W), BG + (255,))

    # luz dourada suave vinda do alto à esquerda
    g = Image.new("L", (W, W), 0)
    ImageDraw.Draw(g).ellipse([-W * 0.35, -W * 0.45, W * 0.65, W * 0.55], fill=120)
    g = g.filter(ImageFilter.GaussianBlur(W * 0.18))
    luz = Image.new("RGBA", (W, W), OURO + (0,))
    luz.putalpha(g)
    img.alpha_composite(luz)
    d = ImageDraw.Draw(img)

    cx, cy = W / 2, W / 2
    r = W * (0.295 if maskable else 0.325)

    # sombra no chão
    sombra = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse([cx - r * 0.62, cy + r * 1.02, cx + r * 0.62, cy + r * 1.26], fill=(0, 0, 0, 130))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(r * 0.09)))

    d = ImageDraw.Draw(img)
    # aro dourado + esfera
    d.ellipse([cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12], fill=OURO)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREME)

    # sombreado suave na base da esfera (recorte dentro do círculo)
    esf = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    de = ImageDraw.Draw(esf)
    de.ellipse([cx - r * 1.3, cy + r * 0.35, cx + r * 1.3, cy + r * 1.9], fill=(196, 176, 128, 120))
    esf = esf.filter(ImageFilter.GaussianBlur(r * 0.16))
    mascara = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mascara).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    img.alpha_composite(Image.composite(esf, Image.new("RGBA", (W, W), (0, 0, 0, 0)), mascara))

    # letra e número
    d = ImageDraw.Draw(img)
    d.text((cx, cy - r * 0.44), "B", font=fonte(int(r * 0.40)), fill=OURO2, anchor="mm")
    d.text((cx, cy + r * 0.20), "7", font=fonte(int(r * 0.80)), fill=TINTA, anchor="mm")

    # máscara arredondada (não-maskable)
    if not maskable:
        m = Image.new("L", (W, W), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, W - 1], radius=int(W * 0.225), fill=255)
        fora = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        fora.paste(img, (0, 0), m)
        img = fora
    return img.resize((tam, tam), Image.LANCZOS)


for tam in (192, 512, 1024):
    desenha(tam).save(PADRAO / f"icon-{tam}.png")
desenha(512, maskable=True).save(PADRAO / "maskable-512.png")
desenha(180).save(PADRAO / "apple-touch-icon.png")
desenha(1024).convert("RGB").save(PADRAO / "play-512.png")
print("ícones gerados em", PADRAO)
