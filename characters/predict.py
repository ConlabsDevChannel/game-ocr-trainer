"""한 글자 PNG를 입력해 최신 문자 모델의 상위 세 후보를 확인합니다."""
import json
from pathlib import Path
import sys
import numpy as np
from tensorflow import keras
import config
from data import read_image, prepare_image


def main():
    if len(sys.argv) < 2:
        print("한 글자 PNG 파일을 predict.cmd 위로 끌어 놓으세요.")
        return
    models = sorted(config.OUTPUT.glob("characters_*/model.keras"))
    if not models:
        raise FileNotFoundError("먼저 characters/run.cmd를 실행하세요.")
    path = models[-1]
    labels = json.loads((path.parent / "labels.json").read_text(encoding="utf8"))
    model = keras.models.load_model(path, compile=False)
    print("사용 모델", path.parent.name)
    for filename in sys.argv[1:]:
        image = prepare_image(read_image(filename))
        scores = model(np.array([np.array(image)]), training=False).numpy()[0]
        top = scores.argsort()[::-1][:3]
        print(Path(filename).name, " ".join(f"{labels[i]} {scores[i]:.1%}" for i in top))


if __name__ == "__main__":
    main()
