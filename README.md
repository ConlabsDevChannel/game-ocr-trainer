# 게임 숫자 학습 연습장

> 소스 코드와 설치에 필요한 파일은 [dev 브랜치](https://github.com/ConlabsDevChannel/game-ocr-trainer/tree/dev)에 있습니다. main에는 소개와 라이선스 문서만 있습니다.

```powershell
git clone -b dev https://github.com/ConlabsDevChannel/game-ocr-trainer.git
cd game-ocr-trainer
```

숫자 0~9와 슬래시를 구분하는 작은 CNN을 학습합니다. 입력 한 장에는 글자가 하나만 들어갑니다. 예를 들어 20/25는 다섯 장으로 잘라야 합니다. 이 프로젝트는 오버레이의 PNG를 읽기만 합니다.

소스 코드는 [Apache-2.0](LICENSE)으로 배포합니다. [외부 라이브러리](THIRD_PARTY_NOTICES.md) · [기여 안내](https://github.com/ConlabsDevChannel/game-ocr-trainer/blob/dev/CONTRIBUTING.md)

## 처음 실행하기

이 저장소에는 이미지, 폰트, 데이터베이스, 사전 학습 모델이 포함되지 않습니다. 직접 사용할 권한이 있는 자료를 준비하세요.

1. PC용 Chrome 또는 Edge에서 font.html을 열고 폰트를 선택한 뒤 **숫자 기본값**을 누릅니다.
2. PNG 11장을 extra에 저장하세요. 다른 글꼴 또는 크기로 글자 모양을 바꿔 한 세트를 더 만들어 validation에 저장합니다. 각 문자에 학습용과 겹치지 않는 검증 원본이 하나 이상 필요합니다. 이미 읽은 원본과 동일한 이미지는 제외합니다.
3. run.cmd를 실행하면 데이터 생성과 학습이 진행됩니다. preview.png와 report.txt를 확인하세요. 한 글자 PNG를 predict.cmd 위에 끌어 놓으면 점수가 표시됩니다.
4. 선택 사항으로 같은 상위 폴더의 game-ocr-overlay에서 sc-single과 sc-observer 템플릿도 가져옵니다. 해당 폴더가 없으면 건너뜁니다. 문자 인식은 [별도 안내](https://github.com/ConlabsDevChannel/game-ocr-trainer/blob/dev/characters/README.md)를 따르세요.

다른 컴퓨터에서는 Python 3.12 64비트와 py 실행기가 필요합니다. 숫자 학습만 할 때에는 이 저장소만 있어도 됩니다. 처음 실행할 때만 전용 가상환경에 패키지를 설치합니다. 설치가 중단되면 이 폴더의 PowerShell에서 다음 명령으로 다시 설치하세요.

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

## 저장된 모델 찾기

학습 한 번에 모델 한 개와 같은 이름의 검증 보고서가 생깁니다. 파일명은 학습이 끝난 컴퓨터의 현지 날짜와 시각입니다.

    trained_model/
        numbers_20261226_204718.keras
        numbers_20261226_204718.txt

predict.cmd와 export_onnx.cmd는 파일명 기준으로 가장 최근 모델을 사용합니다. 새 모델이 없으면 기존 digits.keras를 사용합니다. 프로젝트의 report.txt에는 최신 결과만 표시됩니다. 오버레이에서 사용하는 ONNX 파일은 export_onnx.cmd를 실행할 때만 교체됩니다.

## 한 단계씩 실행하기

    .\.venv\Scripts\python.exe make_dataset.py
    .\.venv\Scripts\python.exe train.py
    .\.venv\Scripts\python.exe predict.py ..\game-ocr-overlay\data\digits\sc-single\2.png

- settings.py에서 원본 위치, 장수, 반복 횟수를 정합니다. SEED를 바꾸면 원본 배정과 변형이 함께 바뀝니다. 비교 실험 중에는 그대로 두세요.
- images.py에서 글자 모양을 바꿉니다. 예를 들어 randint(-2, 2)는 왼쪽이나 오른쪽으로 최대 두 칸 옮긴다는 뜻입니다. 원본 파일은 바뀌지 않습니다.
- make_dataset.py는 파일 이름으로 답을 찾습니다. 2.png와 2_abc.png는 2, slash.png는 /입니다. 세트와 글자별로 원본을 나눠 sources.csv에 기록합니다. 같은 크기와 픽셀의 중복 이미지는 한 번만 씁니다. 한 장뿐인 경우 학습에 남깁니다. 별도 검증 자료가 부족하면 validation 폴더에 각 글자의 새 원본을 추가하세요.
- dataset.npz는 이미지와 정답을 묶은 파일입니다. x_train[0]이 첫 번째 학습 이미지라면 y_train[0]은 그 답입니다. 답 10은 슬래시입니다. 설정에서 이미지 수나 변형을 바꿨다면 다시 생성하세요.
- train.py는 학습 이미지로 연습하고 매 회 검증 이미지로 채점합니다. EPOCHS만 바꾼 경우 이 파일만 실행해도 됩니다. 매번 처음부터 학습하고 검증 오차(val_loss)가 가장 작았던 모델을 trained_model에 저장합니다.
- predict.py는 저장한 모델을 다시 열어 28×28 흑백 이미지의 답을 예측합니다. LABELS 순서는 학습 후 바꾸면 안 됩니다.

## 결과 읽기

검증 수치는 따로 둔 원본에서 만든 변형 이미지의 점수입니다. 같은 글꼴의 비슷한 원본이 양쪽에 있을 수 있고, 검증 결과로 저장할 모델도 고릅니다. 실제 방송 정확도는 새 화면으로 따로 확인하세요.

첫 실험에서는 이전 인게임 화면의 2를 7로 잘못 읽었습니다. 가로획이 꺾인 2와 대각선이 긴 2처럼 같은 숫자라도 글꼴에 따라 모양이 다릅니다. 틀린 모양의 새 원본을 추가할 때는 한 글자만 잘라 2_새글꼴.png처럼 저장하세요. 최종 확인용 화면은 원본 폴더 밖에 남겨 두세요.

이 모델은 한 글자 분류만 담당합니다. 여러 글자의 분리와 실시간 캡처는 game-ocr-overlay에서 처리합니다.

## 인게임 숫자 2 보충 실험

extra/2_ingame.png는 527의 가운데 글자입니다. extra 폴더의 한 글자 PNG는 학습 전용입니다. 2_이름.png처럼 저장하고 run.cmd를 실행하면 됩니다. 기존 원본과 같은 이미지는 중복 추가하지 않습니다. 글자별 생성량은 그대로라서 원본을 추가하면 변형에 쓰는 글자 모양의 비율이 달라집니다.

아래 결과는 개발 당시 로컬 자료로 측정했습니다. 기존 검증 이미지 880장에서는 이전 모델 873개, 새 모델 870개를 맞혔습니다. 이번부터 검증 이미지 생성에 별도 난수 생성기를 쓰므로 새 report.txt의 872개는 다른 변형 이미지로 측정한 결과입니다. 같은 게임 화면의 527, 275, 20/25는 모두 맞혔지만 새로운 게임 화면에서의 성능은 별도로 확인해야 합니다.

## 학습한 모델을 오버레이에 적용하기

1. run.cmd로 학습하고 report.txt와 직접 캡처한 이미지로 결과를 확인합니다.
2. export_onnx.cmd를 실행합니다. 변환에는 저장된 모델과 dataset.npz가 필요합니다. onnx 모듈 오류가 나오면 위의 requirements.txt 설치 명령을 다시 실행하세요.
3. export_onnx.py가 현재 CNN의 가중치를 변환하고 예시 22장의 점수를 비교합니다. 통과하면 옆 프로젝트의 backend/models/digits.onnx를 교체합니다. 옆에 오버레이 프로젝트가 없으면 이 프로젝트 루트에 digits.onnx로 저장합니다. 이전 모델을 보관하려면 먼저 복사해 두세요.
4. 오버레이 서버를 재시작하고 영역의 인식 방식에서 **숫자 · AI 인식 (ONNX)** 를 선택합니다.

이 변환기는 train.py의 현재 구조와 글자 순서에 맞춰져 있습니다. 구조나 입력 규격을 바꾸면 변환기와 오버레이의 ai_digits.py도 확인하세요. 오버레이에는 TensorFlow나 onnx 패키지를 설치할 필요가 없습니다.

## 검토한 AI 오답으로 다시 학습하기

1. 오버레이에서 자동 수집을 켜고 캡처합니다. 중지 후 인식 결과 검토에서 AI 인식을 선택합니다. 글자 분리와 정답을 확인하고 **AI 학습용으로 등록**을 누릅니다.
2. run.cmd를 실행합니다. reviewed.py가 옆 프로젝트의 data/dataset.sqlite3를 읽기 전용으로 열어 모든 프로필과 세트에서 AI 학습용으로 확인한 원본을 가져옵니다. ZIP을 풀거나 파일을 복사할 필요가 없습니다.
3. 콘솔의 AI 검토에서 추가한 학습 원본 수와 sources.csv의 ai_review/ 항목을 확인하세요. 이 경로는 DB에 저장된 글자 식별자입니다. 실제 PNG 파일을 별도로 만들지 않습니다. 중복은 제외하며 보충 자료는 학습용으로만 넣습니다. TRAIN_COUNT는 글자별 최소 생성량입니다. 원본이 더 많으면 가장 많은 글자에 맞춰 생성량을 올립니다.
4. 매번 기존 원본과 검토한 자료를 함께 사용해 처음부터 학습합니다. report.txt와 새로운 게임 화면으로 확인한 다음 export_onnx.cmd를 실행하고 오버레이 서버를 재시작합니다.

settings.py에서 USE_AI_REVIEWS를 False로 바꾸면 AI 검토 자료를 제외할 수 있습니다. 검토 대기 중인 이미지는 이 설정과 관계없이 사용하지 않습니다.

## 폰트에서 학습용 원본 만들기

1. font.html을 PC의 Chrome이나 Edge에서 엽니다. 서버는 필요 없습니다.
2. TTF 또는 OTF를 선택하고 실제 크기와 확대 화면을 비교합니다. 크기, 굵게, 픽셀 이진화를 조절하세요. 미리보기 색상은 저장에 영향을 주지 않습니다.
3. 원본 문장에 여러 줄을 입력하고 아래 글자를 확인한 뒤 PNG 저장을 누릅니다. 공백·탭·줄바꿈은 제외됩니다. 중복 옵션을 끄면 반복한 횟수만큼 별도 파일로 저장합니다. 이 프로젝트의 extra 폴더를 선택하고 쓰기를 허용하세요.
4. run.cmd로 학습합니다. 현재 모델은 0~9와 슬래시만 학습하며 동일한 픽셀은 한 번만 사용합니다. 다른 문자는 U+AC00(가)처럼 유니코드로 파일명을 만들어 저장하며 숫자 모델에서는 제외합니다. 선택한 폰트에 없는 글자는 브라우저가 다른 폰트로 대신 표시할 수 있습니다.

## 문자 모델

한글, 영문, 기호를 함께 학습하려면 [문자 학습기](https://github.com/ConlabsDevChannel/game-ocr-trainer/blob/dev/characters/README.md)를 참조하세요. 실행 파일은 characters/run.cmd와 characters/predict.cmd입니다.
