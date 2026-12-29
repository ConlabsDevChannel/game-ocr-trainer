"""한 글자를 검은 바탕의 28×28 이미지로 만듭니다."""
import numpy as np
from PIL import Image, ImageFilter


def read_digit(path):
    with Image.open(path) as image:
        # RGB 중 가장 밝은 값. 초록 글자와 흰 글자를 모두 살립니다.
        pixels = np.array(image.convert("RGB"))
    gray = pixels.max(axis=2)
    # 여백을 찾을 때만 기준값을 사용하고 실제 획의 밝기는 보존합니다.
    box = Image.fromarray(gray > 100).getbbox()
    if box is None:
        raise ValueError(f"글자가 보이지 않습니다: {path}")
    return Image.fromarray(gray).crop(box)


def draw(digit, height=22, stretch=1.0, dx=0, dy=0):
    width = round(digit.width / digit.height * height * stretch)
    width = max(1, min(width, 24))
    digit = digit.resize((width, height), Image.Resampling.BILINEAR)
    canvas = Image.new("L", (28, 28))
    x = (28 - width) // 2 + dx
    y = (28 - height) // 2 + dy
    canvas.paste(digit, (x, y))
    return canvas


def random_image(digit, rng):
    # 1. 글자의 크기, 폭, 위치를 조금씩 바꿉니다.
    image = draw(digit, height=rng.randint(18, 24),
                 stretch=rng.uniform(0.88, 1.12),
                 dx=rng.randint(-2, 2), dy=rng.randint(-2, 2))

    # 2. 일부 이미지는 살짝 흐리게 만듭니다.
    if rng.random() < 0.5:
        image = image.filter(ImageFilter.GaussianBlur(rng.uniform(0.2, 0.8)))

    # 3. 글자와 배경 밝기를 바꾸고 작은 잡음을 더합니다.
    background = rng.randint(0, 55)
    ink = rng.randint(160, 255)
    pixels = np.array(image, dtype=float) / 255
    noise = np.random.default_rng(rng.randrange(2**32)).normal(0, 6, pixels.shape)
    result = background + pixels * (ink - background) + noise
    return np.clip(result, 0, 255).astype("uint8")
