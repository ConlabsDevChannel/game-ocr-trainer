"""원본 나누기 → 무작위 이미지 생성 → 파일 저장"""
import random
import numpy as np
from PIL import Image
import settings
from reviewed import confirmed_digits
from images import read_digit, random_image


def split_sources(rng):
    train = {}
    valid = {}
    seen = {}
    lines = ["split,label,file"]
    for label in settings.LABELS:
        train[label] = []
        valid[label] = []
        for folder in settings.FOLDERS:
            directory = settings.SOURCE / folder
            if not directory.is_dir():
                continue
            files = []
            for path in sorted(directory.glob("*.png")):
                name = path.stem.split("_")[0]
                if name == "slash":
                    name = "/"
                if name != label:
                    continue
                digit = read_digit(path)
                key = (digit.size, digit.tobytes())
                if key in seen:
                    if seen[key] != label:
                        raise ValueError(f"같은 이미지에 서로 다른 정답이 있습니다: {path}")
                    continue
                seen[key] = label
                files.append((path, digit))

            # 한 장뿐이면 학습에 남깁니다. 검증 원본은 다른 세트에서 가져옵니다.
            rng.shuffle(files)
            count = max(1, round(len(files) * 0.2)) if len(files) >= 2 else 0
            for i, (path, digit) in enumerate(files):
                if i < count:
                    valid[label].append(digit)
                    split = "valid"
                else:
                    train[label].append(digit)
                    split = "train"
                lines.append(f"{split},{label},{folder}/{path.name}")
        # 직접 보충한 한 글자 이미지는 학습에만 사용합니다.
        for path in sorted((settings.HERE / "extra").glob("*.png")):
            name = path.stem.split("_")[0]
            if ("/" if name == "slash" else name) != label:
                continue
            digit = read_digit(path)
            key = (digit.size, digit.tobytes())
            if key in seen:
                if seen[key] != label:
                    raise ValueError(f"정답이 충돌합니다: {path}")
                continue
            seen[key] = label
            train[label].append(digit)
            lines.append(f"train,{label},extra/{path.name}")
        # 공개본에서는 폰트 도구로 만든 별도 검증용 PNG도 사용할 수 있습니다.
        for path in sorted((settings.HERE / "validation").glob("*.png")):
            name = path.stem.split("_")[0]
            if ("/" if name == "slash" else name) != label:
                continue
            digit = read_digit(path)
            key = (digit.size, digit.tobytes())
            if key in seen:
                if seen[key] != label:
                    raise ValueError(f"정답이 충돌합니다: {path}")
                continue
            seen[key] = label
            valid[label].append(digit)
            lines.append(f"valid,{label},validation/{path.name}")
        if not train[label] or not valid[label]:
            raise ValueError(f"{label}의 학습·검증 원본이 부족합니다. extra와 validation에 서로 다른 PNG를 추가하세요.")
        print(label, "학습 원본", len(train[label]), "검증 원본", len(valid[label]))
    # 원본 분할이 끝난 다음에 넣어 검증 데이터는 고정합니다.
    added = 0
    for label, digit, digest in confirmed_digits():
        key = (digit.size, digit.tobytes())
        if key in seen:
            if seen[key] != label:
                raise ValueError(f"검토한 글자가 기존 정답과 충돌합니다: {digest}")
            continue
        seen[key] = label
        train[label].append(digit)
        lines.append(f"train,{label},ai_review/{digest}.png")
        added += 1
    print("AI 검토에서 추가한 학습 원본", added)
    (settings.HERE / "sources.csv").write_text("\n".join(lines), encoding="utf8")
    return train, valid


def generate(sources, count, rng, include_all=False):
    pictures = []
    answers = []
    for number, label in enumerate(settings.LABELS):
        # 학습 원본은 한 번 이상 사용하고 남는 자리를 무작위로 채웁니다.
        chosen = list(sources[label]) if include_all else []
        while len(chosen) < count:
            chosen.append(rng.choice(sources[label]))
        for digit in chosen:
            pictures.append(random_image(digit, rng))
            answers.append(number)
    return np.array(pictures), np.array(answers)


def main():
    rng = random.Random(settings.SEED)
    train, valid = split_sources(rng)
    valid_rng = random.Random(settings.SEED)
    count = max(settings.TRAIN_COUNT, max(len(items) for items in train.values()))
    x_train, y_train = generate(train, count, rng, include_all=True)
    x_valid, y_valid = generate(valid, settings.VALID_COUNT, valid_rng)
    np.savez(settings.DATA, x_train=x_train, y_train=y_train,
             x_valid=x_valid, y_valid=y_valid, labels=settings.LABELS)

    # 각 줄에 같은 글자를 최대 12장씩 보여줍니다.
    rows = []
    for i in range(len(settings.LABELS)):
        rows.append(np.hstack(x_train[y_train == i][:12]))
    preview = Image.fromarray(np.vstack(rows))
    preview.resize((preview.width * 2, preview.height * 2)).save(settings.HERE / "preview.png")
    print("학습", len(x_train), "검증", len(x_valid), "생성 완료")


if __name__ == "__main__":
    main()
