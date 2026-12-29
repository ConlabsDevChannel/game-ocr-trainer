"""dataset.npz를 읽고 학습할 때마다 가장 좋은 모델을 새 파일로 저장합니다."""
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

import numpy as np
from tensorflow import keras
from tensorflow.keras import layers
import settings


def build_model():
    model = keras.Sequential([
        layers.Input(shape=(28, 28)),
        layers.Rescaling(1 / 255),        # 밝기 0~255를 0~1로 변환
        layers.Reshape((28, 28, 1)),      # 흑백 한 채널
        layers.Conv2D(12, 3, activation="relu"),  # 짧은 선과 모서리 찾기
        layers.MaxPooling2D(),            # 가로와 세로를 절반으로
        layers.Conv2D(24, 3, activation="relu"),
        layers.MaxPooling2D(),
        layers.Flatten(),                 # 찾은 특징을 한 줄로 펴기
        layers.Dense(48, activation="relu"),
        layers.Dense(len(settings.LABELS), activation="softmax"),
    ])
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    return model


def train(checkpoint):
    if not settings.DATA.exists():
        raise FileNotFoundError("먼저 make_dataset.py를 실행하세요.")
    data = np.load(settings.DATA)
    if str(data["labels"]) != settings.LABELS:
        raise ValueError("정답 순서가 달라졌습니다. 데이터셋을 다시 만드세요.")
    keras.utils.set_random_seed(settings.SEED)
    model = build_model()
    best = keras.callbacks.ModelCheckpoint(
        str(checkpoint), monitor="val_loss", save_best_only=True)
    model.fit(data["x_train"], data["y_train"],
              validation_data=(data["x_valid"], data["y_valid"]),
              epochs=settings.EPOCHS, batch_size=settings.BATCH_SIZE,
              callbacks=[best], verbose=2)

    # 저장된 모델을 다시 열어 글자별로 맞힌 수를 확인합니다.
    model = keras.models.load_model(checkpoint, compile=False)
    scores = model.predict(data["x_valid"], verbose=0)
    predicted = scores.argmax(axis=1)
    correct = predicted == data["y_valid"]
    lines = [f"검증 결과 {correct.sum()}/{len(correct)} ({correct.mean():.2%})"]
    for i, label in enumerate(settings.LABELS):
        group = correct[data["y_valid"] == i]
        lines.append(f"{label} : {group.sum()}/{len(group)}")
    report = "\n".join(lines)
    return report


def main():
    folder = settings.MODEL_DIR
    folder.mkdir(parents=True, exist_ok=True)

    # 학습 중이거나 중단된 파일은 예측과 ONNX 변환에 사용되지 않게 합니다.
    with TemporaryDirectory(dir=folder) as temp:
        checkpoint = Path(temp) / "best.keras"
        report = train(checkpoint)
        while True:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            model_path = folder / f"numbers_{timestamp}.keras"
            if not model_path.exists():
                checkpoint.rename(model_path)
                break
            sleep(1)  # 같은 초에 저장된 모델이 있으면 다음 초를 기다립니다.

    print("저장 모델", model_path)
    print(report)
    model_path.with_suffix(".txt").write_text(report, encoding="utf8")
    (settings.HERE / "report.txt").write_text(report, encoding="utf8")


if __name__ == "__main__":
    main()
