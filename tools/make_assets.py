"""Gera assets/print.png e assets/demo.gif com PIL (desenho da guarita)."""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONTES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
          "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
          "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"]


def fonte(tamanho, negrito=False):
    for caminho in FONTES:
        if os.path.exists(caminho) and (not negrito or "Bold" in caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


TIJOLO, MADEIRA, PAPEL = (116, 70, 52), (74, 56, 38), (253, 246, 223)
TINTA, VERDE, VERMELHO, AMBAR = (46, 42, 32), (63, 122, 78), (179, 64, 46), (255, 184, 77)


def parede_tijolos(d, w, h):
    d.rectangle([0, 0, w, h], fill=TIJOLO)
    for y in range(0, h, 28):
        d.line([0, y, w, y], fill=(100, 58, 43), width=2)
        for x in range((y // 28 % 2) * 38, w, 76):
            d.line([x, y, x, y + 28], fill=(100, 58, 43), width=2)


def monitor(d, x, y, w, h, rotulo, cena):
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(17, 17, 17),
                        outline=(34, 32, 28), width=6)
    d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], fill=(34, 56, 74))
    d.rectangle([x + 8, y + h - 42, x + w - 8, y + h - 8], fill=(58, 63, 53))
    if cena == 0:  # portão
        for i in range(7):
            bx = x + 34 + i * (w - 68) // 6
            d.rectangle([bx, y + 40, bx + 5, y + h - 46], fill=(159, 180, 192))
        d.ellipse([x + w - 52, y + 18, x + w - 28, y + 42], fill=(232, 226, 200))
    elif cena == 1:  # garagem
        for i, cor in enumerate([(122, 74, 56), (74, 97, 114)]):
            cx = x + 26 + i * (w // 2)
            d.rounded_rectangle([cx, y + h - 74, cx + w // 2 - 44, y + h - 46], 8, fill=cor)
            d.rounded_rectangle([cx + 12, y + h - 90, cx + w // 2 - 58, y + h - 72], 6,
                                fill=(34, 38, 43))
    elif cena == 2:  # corredor
        d.polygon([(x + w // 3, y + 34), (x + 2 * w // 3, y + 34),
                   (x + w - 26, y + h - 12), (x + 26, y + h - 12)], fill=(110, 99, 80))
        d.rectangle([x + w // 2 - 15, y + 48, x + w // 2 + 15, y + h - 52], fill=(58, 47, 34))
    else:  # pátio
        d.ellipse([x + w - 92, y + 22, x + w - 34, y + 80], fill=(44, 74, 51))
        d.rectangle([x + w - 66, y + 74, x + w - 59, y + h - 42], fill=(58, 44, 30))
        d.rectangle([x + 36, y + h - 62, x + 108, y + h - 54], fill=(138, 106, 72))
    for yy in range(y + 10, y + h - 10, 4):  # scanlines
        d.line([x + 8, yy, x + w - 8, yy], fill=(0, 0, 0))
    d.text((x + 14, y + h - 30), rotulo, font=fonte(14, True), fill=(216, 255, 216))
    d.text((x + w - 62, y + 14), "● REC", font=fonte(13, True), fill=(255, 90, 77))


def livro(d, x, y, w, h, linhas, carimbo=None):
    d.rectangle([x, y, x + w, y + h], fill=PAPEL, outline=(184, 166, 124), width=2)
    d.rectangle([x, y, x + 34, y + h], fill=(216, 201, 163))
    for yy in range(y + 16, y + h - 8, 28):
        d.ellipse([x + 9, yy, x + 19, yy + 10], outline=(85, 85, 85), width=2)
    for yy in range(y + 44, y + h, 28):
        d.line([x + 40, yy, x + w - 12, yy], fill=(201, 212, 224))
    d.text((x + 46, y + 12), "Livro de ocorrências", font=fonte(21, True), fill=TINTA)
    for i, linha in enumerate(linhas):
        d.text((x + 46, y + 52 + i * 28), linha, font=fonte(15), fill=TINTA)
    if carimbo:
        cx, cy = x + w - 168, y + h - 64
        d.rectangle([cx, cy, cx + 142, cy + 38], outline=VERMELHO, width=3)
        d.text((cx + 12, cy + 8), carimbo, font=fonte(17, True), fill=VERMELHO)


def cena(w, h, rondas_feitas=2, carimbo=None, hora="22:00"):
    img = Image.new("RGB", (w, h), TIJOLO)
    d = ImageDraw.Draw(img)
    parede_tijolos(d, w, h)
    margem = 34
    d.rectangle([margem, 26, w - margem, h - 26], fill=(239, 230, 207),
                outline=MADEIRA, width=10)
    d.rectangle([margem, 26, w - margem, 82], fill=MADEIRA)
    d.text((margem + 18, 40), "GUARITA · ARA 583", font=fonte(25, True),
           fill=(242, 231, 201))
    d.rectangle([w - margem - 150, 36, w - margem - 18, 72], fill=(28, 23, 16))
    d.text((w - margem - 138, 43), hora, font=fonte(21, True), fill=AMBAR)
    d.rectangle([margem, 82, w - margem, 116], fill=(247, 232, 176))
    d.text((margem + 16, 90), "Registro organizacional — não é sistema de vigilância",
           font=fonte(16, True), fill=(110, 88, 30))
    # parede de monitores
    mx, my = margem + 16, 132
    mw = (w // 2 - margem - 40) // 2
    rotulos = ["CAM 01 PORTÃO", "CAM 02 GARAGEM", "CAM 03 CORREDOR", "CAM 04 PÁTIO"]
    for i in range(4):
        monitor(d, mx + (i % 2) * (mw + 12), my + (i // 2) * 168, mw, 156, rotulos[i], i)
    d.ellipse([mx + 6, my + 352, mx + 44, my + 390], fill=(224, 138, 60),
              outline=(34, 32, 28), width=3)
    d.text((mx + 56, my + 356), "Plantão: alerta (54/100)", font=fonte(18, True), fill=TINTA)
    d.text((mx + 56, my + 380), "2 rondas atrasadas · 1 ocorrência vencida",
           font=fonte(14), fill=(107, 96, 70))
    # livro
    lx = w // 2 + 8
    livro(d, lx, 132, w - margem - lx - 16, 300, [
        "OC-104 · 19:15 — cerca do fundo",
        "   com vão aberto (crítica)",
        "OC-102 · 14:20 — portão não trava",
        "   sozinho (alta, em andamento)",
        "OC-101 · 19:52 — lâmpada da",
        "   garagem queimada (baixa)",
        "OC-103 · ontem — barulho no salão",
    ], carimbo=carimbo)
    # prancheta de rondas
    pontos = ["Portaria", "Garagem", "Salão", "Quadra", "Máquinas"]
    py = 452
    d.rectangle([lx, py, w - margem - 16, h - 44], fill=PAPEL,
                outline=(184, 166, 124), width=2)
    d.rectangle([lx + (w - margem - 16 - lx) // 2 - 45, py - 9,
                 lx + (w - margem - 16 - lx) // 2 + 45, py + 11],
                fill=(154, 160, 166), outline=(109, 114, 120), width=2)
    d.text((lx + 18, py + 16), "Prancheta de rondas", font=fonte(18, True), fill=TINTA)
    for i, nome in enumerate(pontos):
        yy = py + 52 + i * 30
        feito = i < rondas_feitas
        d.rectangle([lx + 18, yy, lx + 36, yy + 18], outline=TINTA, width=2)
        if feito:
            d.line([lx + 20, yy + 9, lx + 26, yy + 16], fill=VERDE, width=3)
            d.line([lx + 26, yy + 16, lx + 35, yy + 2], fill=VERDE, width=3)
        d.text((lx + 46, yy), nome, font=fonte(16), fill=TINTA)
        estado = "em dia" if i < 3 else "atrasado"
        d.text((w - margem - 130, yy), estado, font=fonte(15, True),
               fill=VERDE if i < 3 else VERMELHO)
    return img


def main():
    assets = os.path.join(RAIZ, "assets")
    os.makedirs(assets, exist_ok=True)
    cena(1200, 760, rondas_feitas=3, carimbo="VENCIDA").save(
        os.path.join(assets, "print.png"))
    quadros = []
    for passo in range(12):
        feitas = min(5, passo // 2)
        carimbo = "VENCIDA" if passo >= 8 else None
        hora = f"22:{passo:02d}"
        quadros.append(cena(900, 620, rondas_feitas=feitas,
                            carimbo=carimbo, hora=hora))
    quadros[0].save(os.path.join(assets, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
