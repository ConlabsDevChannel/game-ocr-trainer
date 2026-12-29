"""사람이 AI 학습용으로 확인한 글자만 읽습니다. 검토 대기 DB는 열지 않습니다."""
import io
import sqlite3
from contextlib import closing

import numpy as np
from PIL import Image

import settings


def confirmed_digits():
    database = settings.SOURCE.parent / "dataset.sqlite3"
    if not settings.USE_AI_REVIEWS or not database.exists():
        return

    # 실수로 오버레이의 데이터를 수정하지 않도록 읽기 전용으로 엽니다.
    connection = sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)
    with closing(connection) as db:
        columns = [row[1] for row in db.execute("PRAGMA table_info(glyphs)")]
        if "ai_mode" not in columns:
            return
        query = """SELECT label, png, ai_mode, digest FROM glyphs
                   WHERE ai_mode IS NOT NULL ORDER BY label, digest"""
        for label, png, mode, digest in db.execute(query):
            if label not in settings.LABELS:
                continue
            # 검토에서 이미 한 글자씩 잘랐으므로 다시 이진화하지 않습니다.
            with Image.open(io.BytesIO(png)) as image:
                rgb = np.array(image.convert("RGB"))
                if mode == "max":
                    digit = Image.fromarray(rgb.max(axis=2))
                elif mode == "white":
                    digit = Image.fromarray(rgb.min(axis=2))
                else:
                    digit = image.convert("L")
            yield label, digit, digest
