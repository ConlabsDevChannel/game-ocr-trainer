"""폰트 생성기의 파일 이름을 정답으로 변환하고 학습 이미지를 준비합니다."""
from collections import defaultdict
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import config


def label_from_path(path):
    name = path.stem.split("_")[0]
    if name == "slash":
        return "/"
    if name.startswith("U+"):
        # 예: U+AC00 → 가. 조합 문자는 여러 코드가 연결됩니다.
        return "".join(chr(int(code.removeprefix("U+"), 16)) for code in name.split("-"))
    if len(name) == 1 and not name.isspace():
        return name
    return None


def read_image(path):
    with Image.open(path) as image:
        pixels = np.array(image.convert("RGB"))
    return Image.fromarray(pixels.max(axis=2))


def add(sources, label, image):
    if not label or label.isspace():
        return
    if image.getextrema()[1] == 0:
        raise ValueError(f"빈 이미지입니다. 글자를 확인하세요: {label}")
    sample = prepare_image(image)
    sources[label][sample.tobytes()] = sample  # 똑같은 글자는 한 번만 사용


def prepare_image(image):
    # 점과 쉼표의 크기를 유지하기 위해 정사각형 원본의 여백도 보존합니다.
    square = Image.new("L", (max(image.size), max(image.size)))
    square.paste(image, ((square.width-image.width)//2, (square.height-image.height)//2))
    return square.resize((32, 32), Image.Resampling.BILINEAR)


def load_sources():
    sources = defaultdict(dict)
    for folder in config.INPUTS:
        for path in sorted(folder.glob("*.png")):
            label = label_from_path(path)
            if label:
                add(sources, label, read_image(path))
    print("PNG에서 읽은 글자 종류", len(sources))
    if config.USE_EXAMPLES:
        for filename in config.FONTS:
            font = ImageFont.truetype(filename, config.FONT_SIZE)
            for label in sorted(set(config.TEXT)):
                if label.isspace():
                    continue
                left, top, right, bottom = font.getbbox(label)
                image = Image.new("L", (right-left+6, bottom-top+6))
                ImageDraw.Draw(image).text((3-left, 3-top), label, font=font, fill=255)
                add(sources, label, image)
    if len(sources) < 2:
        raise ValueError("서로 다른 글자가 두 종류 이상 필요합니다.")
    return sources


def augment(image, rng):
    size = rng.randint(27, 32)
    small = image.resize((size, size), Image.Resampling.BILINEAR)
    canvas = Image.new("L", (32, 32))
    canvas.paste(small, (rng.randint(0, 32-size), rng.randint(0, 32-size)))
    if rng.random() < 0.4:
        canvas = canvas.filter(ImageFilter.GaussianBlur(rng.uniform(0.2, 0.7)))
    background = rng.randint(0, 35)
    return np.array(canvas.point(lambda v: v * 0.8 + background))


def make_data():
    sources = load_sources()
    labels = sorted(sources)
    rng = random.Random(config.SEED)
    train, answers, valid, expected = [], [], [], []
    held_out = 0
    for index, label in enumerate(labels):
        originals = list(sources[label].values())
        rng.shuffle(originals)
        # 한 장뿐이면 학습에만 넣습니다. 검증에 같은 원본을 쓰지 않습니다.
        if len(originals) > 1:
            test_image = originals.pop()
            held_out += 1
            for _ in range(config.VALID_COUNT):
                valid.append(augment(test_image, rng))
                expected.append(index)
        for i in range(max(config.TRAIN_COUNT, len(originals))):
            train.append(augment(originals[i % len(originals)], rng))
            answers.append(index)
    print("전체 글자 종류", len(labels), "검증 가능한 종류", held_out)
    print("학습 이미지", len(train), "검증 이미지", len(valid))
    test = (np.array(valid), np.array(expected)) if valid else None
    return labels, np.array(train), np.array(answers), test
