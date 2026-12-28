#!/usr/bin/env python3
"""Gera og-image.jpg (1200x630) e loja/grafico-destaque.png (1024x500) do Bingo da Família."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
F = "/usr/share/fonts/truetype/dejavu/"

BG = (10, 16, 36)
CARD = (19, 28, 56)
CARD2 = (27, 38, 71)
LINHA = (39, 52, 92)
OURO = (242, 193, 78)
TINTA = (23, 32, 58)
CREME = (251, 246, 233)
TXT = (242, 245, 251)
MUT = (147, 160, 191)
LETRAS = "BINGO"


def fonte(nome, tam):
    try:
        return ImageFont.truetype(F + nome, tam)
    except Exception:
        return ImageFont.load_default()


def fundo(W, H):
    img = Image.new("RGB", (W, H), BG)
    g = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(g).ellipse([W * 0.2, -H * 0.5, W * 1.5, H * 1.4], fill=120)
    g = g.filter(ImageFilter.GaussianBlur(W * 0.12)).resize((W, H), Image.LANCZOS)
    luz = Image.new("RGB", (W, H), OURO)
    img.paste(luz, (0, 0), g)
    mg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mg).rectangle([0, 0, int(W * 0.62), H], fill=240)
    img.paste(Image.new("RGB", (W, H), BG), (0, 0), mg.filter(ImageFilter.GaussianBlur(70)))
    return img


def bola(d, cx, cy, r):
    d.ellipse([cx - r * 1.1, cy - r * 1.1, cx + r * 1.1, cy + r * 1.1], fill=OURO)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREME)
    d.text((cx, cy - r * 0.42), "B", font=fonte("DejaVuSerif-Bold.ttf", int(r * 0.42)), fill=(214, 154, 38), anchor="mm")
    d.text((cx, cy + r * 0.2), "7", font=fonte("DejaVuSerif-Bold.ttf", int(r * 0.82)), fill=TINTA, anchor="mm")


def cartela(d, x, y, cw, ch, gap, marcados):
    """5x5 com LIVRE no centro; marcados = índices acesos."""
    cs = cw
    for r in range(5):
        for c in range(5):
            i = r * 5 + c
            cx0, cy0 = x + c * (cs + gap), y + r * (cs + gap)
            if i == 12:
                d.rounded_rectangle([cx0, cy0, cx0 + cs, cy0 + cs], radius=int(cs * 0.18), fill=OURO)
                d.text((cx0 + cs / 2, cy0 + cs / 2), "LIVRE", font=fonte("DejaVuSans-Bold.ttf", max(7, int(cs * 0.2))), fill=TINTA, anchor="mm")
                continue
            cor = OURO if i in marcados else CREME
            d.rounded_rectangle([cx0, cy0, cx0 + cs, cy0 + cs], radius=int(cs * 0.18), fill=cor)
            n = str(c * 15 + (r * 2 + c * 3) % 15 + 1)
            d.text((cx0 + cs / 2, cy0 + cs / 2), n, font=fonte("DejaVuSerif-Bold.ttf", int(cs * 0.46)),
                   fill=TINTA, anchor="mm")


def moldura_topo(d, x, y, tam_txt, tam_sub):
    d.text((x, y), "BINGO DA FAMÍLIA", font=fonte("DejaVuSans-Bold.ttf", tam_txt), fill=OURO)
    d.text((x, y + tam_txt * 1.25), "sortear · cartelas · bingo validado", font=fonte("DejaVuSans.ttf", tam_sub), fill=MUT)


def og():
    W, H = 1200, 630
    img = fundo(W, H)
    d = ImageDraw.Draw(img)
    moldura_topo(d, 64, 70, 26, 21)
    d.text((64, 150), "Gere as cartelas,\nsorteie com animação\ne valide o bingo.", font=fonte("DejaVuSerif-Bold.ttf", 52), fill=TXT, spacing=8)
    for i, t in enumerate(["75 e 90 bolas", "offline", "sem cadastro"]):
        x = 64 + i * 232
        d.rounded_rectangle([x, 470, x + 212, 516], radius=23, outline=OURO, width=2)
        d.text((x + 106, 493), t, font=fonte("DejaVuSans-Bold.ttf", 19), fill=OURO, anchor="mm")

    # mock do celular
    px0, py0, px1, py1 = 760, 44, 1130, 640
    d.rounded_rectangle([px0, py0, px1, py1], radius=44, fill=(7, 12, 28), outline=LINHA, width=3)
    d.rounded_rectangle([px0 + 16, py0 + 16, px1 - 16, py1 - 16], radius=34, fill=CARD)
    bola(d, (px0 + px1) / 2, py0 + 135, 74)
    d.text(((px0 + px1) / 2, py0 + 240), "Bolinha sorteada", font=fonte("DejaVuSans.ttf", 18), fill=MUT, anchor="mm")
    cartela(d, px0 + 52, py0 + 272, 40, 40, 7, {0, 1, 2, 5, 6, 17})
    d.text(((px0 + px1) / 2, py1 - 44), "BINGO! Cartela 07 · linha 1", font=fonte("DejaVuSans-Bold.ttf", 18), fill=OURO, anchor="mm")
    img.save(RAIZ / "og-image.jpg", quality=88, optimize=True)


def destaque():
    W, H = 1024, 500
    img = fundo(W, H)
    d = ImageDraw.Draw(img)
    moldura_topo(d, 50, 52, 22, 18)
    d.text((50, 122), "Bingo de verdade,\nsem internet e sem\ncadastro.", font=fonte("DejaVuSerif-Bold.ttf", 44), fill=TXT, spacing=6)
    d.text((50, 400), "heverus.github.io/bingo", font=fonte("DejaVuSans.ttf", 20), fill=MUT)

    px0, py0, px1, py1 = 676, 36, 972, 476
    d.rounded_rectangle([px0, py0, px1, py1], radius=38, fill=(7, 12, 28), outline=LINHA, width=3)
    d.rounded_rectangle([px0 + 14, py0 + 14, px1 - 14, py1 - 14], radius=28, fill=CARD)
    bola(d, (px0 + px1) / 2, py0 + 122, 64)
    cartela(d, px0 + 44, py0 + 222, 31, 31, 6, {0, 1, 2, 3, 4, 12})
    (RAIZ / "loja").mkdir(exist_ok=True)
    img.save(RAIZ / "loja" / "grafico-destaque.png", optimize=True)


if __name__ == "__main__":
    og()
    destaque()
    print("og-image.jpg e loja/grafico-destaque.png gerados")
