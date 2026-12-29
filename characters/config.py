"""문자 모델 전용 설정. 숫자 모델의 settings.py와 독립적입니다."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = [HERE / "input", HERE.parent / "extra"]
OUTPUT = HERE / "trained_model"

# 저장한 PNG만 사용하려면 False로 바꾸세요.
USE_EXAMPLES = True
TEXT = """ABCDEFGHIJKLMNOPQRSTUVWXYZ
abcdefghijklmnopqrstuvwxyz
0123456789
가나다라마바사아자차카타파하
스타크래프트미네랄가스인구수선수이름경기시간승패한글테스트안녕하세요
!@#$%^&*()-_+=[]{}:;,.?/<>"""
FONTS = ["malgun.ttf", "malgunbd.ttf", "malgunsl.ttf"]
FONT_SIZE = 26

SEED = 42
TRAIN_COUNT = 80    # 글자마다 만드는 학습 이미지 개수
VALID_COUNT = 12    # 글자마다 만드는 검증 이미지 개수
EPOCHS = 8
