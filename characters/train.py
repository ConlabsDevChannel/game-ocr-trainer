"""문자 단위 분류 모델을 새로 학습합니다."""
import json
from datetime import datetime
from tensorflow import keras
from tensorflow.keras import layers
import config
from data import make_data


def build_model(count):
    model = keras.Sequential([
        layers.Input(shape=(32, 32)),
        layers.Rescaling(1/255),
        layers.Reshape((32, 32, 1)),
        layers.Conv2D(16, 3, activation="relu"),
        layers.MaxPooling2D(),
        layers.Conv2D(32, 3, activation="relu"),
        layers.MaxPooling2D(),
        layers.Flatten(),
        layers.Dense(128, activation="relu"),
        layers.Dense(count, activation="softmax"),  # 실제 글자 수에 맞춤
    ])
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    return model


def main():
    keras.utils.set_random_seed(config.SEED)
    labels, images, answers, test = make_data()
    model = build_model(len(labels))
    # 검증 원본이 없으면 마지막 회차의 모델을 사용합니다.
    callbacks = []
    if test is not None:
        callbacks.append(keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=config.EPOCHS, restore_best_weights=True))
    model.fit(images, answers, validation_data=test, callbacks=callbacks,
              epochs=config.EPOCHS, batch_size=64, verbose=2)

    report = "독립 검증 원본 없음"
    if test is not None:
        _, accuracy = model.evaluate(*test, verbose=0)
        report = f"검증 정확도 {accuracy:.2%} ({len(set(test[1]))}/{len(labels)}종 검증)"
    name = datetime.now().strftime("characters_%Y%m%d_%H%M%S_%f")
    folder = config.OUTPUT / name
    folder.mkdir(parents=True)
    # 출력 번호와 글자 순서는 모델마다 달라서 항상 함께 저장합니다.
    (folder / "labels.json").write_text(json.dumps(labels, ensure_ascii=False), encoding="utf8")
    (folder / "report.txt").write_text(report, encoding="utf8")
    model.save(folder / "model.keras")
    print(report)
    print("저장 위치", folder)


if __name__ == "__main__":
    main()
