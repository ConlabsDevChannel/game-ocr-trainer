# 처음에는 이 파일의 숫자만 바꿔 보세요.
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "game-ocr-overlay" / "data" / "digits"
FOLDERS = ["sc-single", "sc-observer"]
LABELS = "0123456789/"  # 모델이 답을 내놓는 순서

SEED = 42              # 같은 수를 쓰면 같은 이미지가 생성됩니다.
TRAIN_COUNT = 500      # 글자 하나당 학습 이미지 수
VALID_COUNT = 80       # 글자 하나당 검증 이미지 수
EPOCHS = 10            # 전체 학습 자료를 반복해서 보는 횟수
BATCH_SIZE = 64        # 한 번에 처리할 이미지 수

DATA = HERE / "dataset.npz"
MODEL_DIR = HERE / "trained_model"
USE_AI_REVIEWS = True  # 인식 결과 검토에서 직접 확인한 글자를 학습에 추가


def latest_model():
    """완료된 학습 중 가장 최근 모델을 찾습니다."""
    models = sorted(MODEL_DIR.glob("numbers_????????_??????.keras"))
    if models:
        return models[-1]

    old_model = HERE / "digits.keras"
    if old_model.exists():
        return old_model
    raise FileNotFoundError("저장된 모델이 없습니다. 먼저 run.cmd를 실행하세요.")
