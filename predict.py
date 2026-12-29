"""한 글자짜리 PNG 파일을 이 스크립트에 전달해 테스트합니다."""
import sys
from pathlib import Path
import numpy as np
from tensorflow import keras
from images import read_digit, draw
import settings

if len(sys.argv) < 2:
    print("한 글자 PNG를 predict.cmd 위로 끌어 놓으세요.")
    sys.exit(1)

model_path = settings.latest_model()
print("사용 모델", model_path.name)
model = keras.models.load_model(model_path, compile=False)
for filename in sys.argv[1:]:
    path = Path(filename)
    image = draw(read_digit(path))
    scores = model.predict(np.array([image]), verbose=0)[0]
    best = scores.argmax()
    print(path.name, "예측", settings.LABELS[best], "점수", f"{scores[best]:.1%}")
