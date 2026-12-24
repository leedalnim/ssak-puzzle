# 🎮 쓱싹퍼즐

한붓그리기 × 청소 퍼즐. 방 한 칸을 닦는 것에서 시작해, 동네 알바를 하나씩 해내며 다시 세상 밖으로 나가는 도트 게임입니다.

- **플레이**: https://leedalnim.github.io/ssak-puzzle/ (→ `pixel/` 로 바로 이동)
- **이전 버전(백업)**: https://leedalnim.github.io/ssak-puzzle/classic/

| 폴더 | 내용 |
|---|---|
| `pixel/` | 지금 게임. HTML5 Canvas + JS 모듈, 빌드 없음 |
| `classic/` | 예전 버전 전체(게임·그림·도구·설명). 더 고치지 않는다 |
| `tools/` | 도트 그림과 판을 만드는 파이썬 도구, 자동 시험 |

```bash
python3 -m http.server 8000             # http://localhost:8000
python3 tools/gen_pixel_places.py       # 그림 + 판 전부 다시 만들기 (--art: 그림만)
python3 tools/gen_pixel_og.py           # 카카오톡 공유 그림
node tools/test_pixel.mjs               # 자동 시험
node classic/tools/test_game.mjs        # 이전 버전 시험
```
