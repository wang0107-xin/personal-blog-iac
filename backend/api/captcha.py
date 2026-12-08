
import io
import random

from PIL import Image, ImageDraw, ImageFont


def generate_captcha():

    text = ''.join(random.choices('0123456789', k=4))

    img = Image.new('RGB', (120, 40), color='white')
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype('arial.ttf', 26)
    except OSError:
        font = ImageFont.load_default()

    draw.text((18, 5), text, fill='black', font=font)

    # 画 3 条干扰线
    for _ in range(3):
        x1 = random.randint(0, 120)
        y1 = random.randint(0, 40)
        x2 = random.randint(0, 120)
        y2 = random.randint(0, 40)
        draw.line((x1, y1, x2, y2), fill='gray')

    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return text, buf.getvalue()
