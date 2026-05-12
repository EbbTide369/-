from pathlib import Path

import cv2
from PIL import Image, ImageChops, ImageDraw, ImageFont


OUT_DIR = Path("outputs")
PNG_PATH = OUT_DIR / "clean_qr_label_custom.png"
PDF_PATH = OUT_DIR / "clean_qr_label_custom.pdf"

QR_CONTENT = "http://yly23xiao.cn/cuit/?type=2&qrCode=323070709083"
TITLE = "成都信息工程大学"
CAMPUS = "航空港校区"
CODE = "323070709083"
PLATE = "川AAC9083"

PINGFANG = (
    "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/"
    "86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc"
)
ARIAL_UNICODE = "/Library/Fonts/Arial Unicode.ttf"


def font(size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    for path in (PINGFANG, ARIAL_UNICODE):
        try:
            return ImageFont.truetype(path, size=size, index=index)
        except OSError:
            continue
    return ImageFont.load_default()


def make_qr(data: str, size: int) -> Image.Image:
    params = cv2.QRCodeEncoder_Params()
    params.correction_level = cv2.QRCodeEncoder_CORRECT_LEVEL_H
    encoder = cv2.QRCodeEncoder_create(params)
    qr = encoder.encode(data)
    qr_img = Image.fromarray(qr).convert("L")
    if qr_img.getpixel((0, 0)) == 0:
        qr_img = ImageChops.invert(qr_img)

    # Add quiet zone before scaling so scanners have a clean margin.
    modules = qr_img.size[0]
    quiet = 4
    expanded = Image.new("L", (modules + quiet * 2, modules + quiet * 2), 255)
    expanded.paste(qr_img, (quiet, quiet))
    return expanded.resize((size, size), Image.Resampling.NEAREST).convert("RGB")


def centered(draw: ImageDraw.ImageDraw, xy, text: str, fnt, fill=(16, 18, 22)):
    x, y, w = xy
    bbox = draw.textbbox((0, 0), text, font=fnt)
    draw.text((x + (w - (bbox[2] - bbox[0])) / 2, y), text, font=fnt, fill=fill)


def main():
    OUT_DIR.mkdir(exist_ok=True)

    # 300 DPI, about 130 x 87 mm. Same landscape feel as the source plate.
    width, height = 1537, 1032
    img = Image.new("RGB", (width, height), (248, 248, 244))
    draw = ImageDraw.Draw(img)

    ink = (18, 22, 30)
    border = (34, 38, 44)

    # Subtle printable plate boundary.
    margin = 44
    draw.rounded_rectangle(
        (margin, margin, width - margin, height - margin),
        radius=22,
        outline=border,
        width=5,
        fill=(246, 246, 241),
    )

    title_font = font(102, 1)
    label_font = font(72, 1)
    value_font = font(70, 0)
    plate_font = font(76, 1)

    centered(draw, (0, 78, width), TITLE, title_font, ink)

    qr_size = 660
    qr = make_qr(QR_CONTENT, qr_size)
    qr_x, qr_y = 112, 245
    img.paste(qr, (qr_x, qr_y))

    text_x = 890
    y = 285
    draw.text((text_x, y), CAMPUS, font=label_font, fill=ink)

    y += 120
    draw.text((text_x, y), "编码", font=label_font, fill=ink)
    y += 92
    draw.text((text_x, y), CODE, font=value_font, fill=ink)

    y += 135
    draw.text((text_x, y), "车牌:", font=label_font, fill=ink)
    y += 96
    draw.text((text_x, y), PLATE, font=plate_font, fill=ink)

    img.save(PNG_PATH, quality=95)
    img.save(PDF_PATH, "PDF", resolution=300.0)
    print(PNG_PATH.resolve())
    print(PDF_PATH.resolve())


if __name__ == "__main__":
    main()
