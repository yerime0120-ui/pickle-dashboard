# AI 비서실 · 현황판

휴대폰 홈 화면에 앱처럼 띄워 쓰는 1인 현황판입니다. 정적 HTML 한 장이라 서버가 필요 없고,
`data.json` 한 파일만 바꾸면 화면 내용이 바뀝니다.

- 주소: `https://yerime0120-ui.github.io/pickle-dashboard/` (GitHub Pages, `main` 브랜치 `/`)
- 홈 화면 추가: iOS Safari는 공유 → **홈 화면에 추가**, Android Chrome은 ⋮ → **홈 화면에 추가**

## 구성

| 경로 | 내용 |
| --- | --- |
| `index.html` | 현황판 화면 (fetch 실패 시 내장 스냅샷으로도 표시) |
| `data.json` | 화면에 들어가는 모든 데이터 — **이 파일만 갱신하면 됩니다** |
| `manifest.json` / `sw.js` | 홈 화면 앱 설치, 오프라인 캐시 |
| `icons/` | 앱 아이콘 (192/512/maskable/apple-touch) |
| `auction-calculator/` | 아파트 경매 입찰가 계산기 |
| `shorts-maker/` | 전문직 숏폼 쇼츠메이커 |
| `landing-page/` | 바어브랩 서비스 소개 랜딩 |

## data.json 갱신 방법

`tools/update_data.py`가 부분 패치를 받아 `data.json`을 갱신하고, 원하면 커밋·푸시까지 합니다.

```bash
# 시세만 갱신하는 예
python3 tools/update_data.py --patch '{"price":{"card":2677810,"cash":2379000,"checked_at":"2026-12-01 10:30"}}' --push

# 브리핑만 갱신하는 예
python3 tools/update_data.py --patch '{"weather":{"current":3,"high":9,"low":-2},"culture":{"name":"국립현대미술관 서울"}}' --push
```

값은 부분만 넣으면 되고(깊은 병합), `generated_at`·`generated_label`은 자동으로 현재 시각(KST)으로 바뀝니다.
푸시 후 1~2분이면 GitHub Pages에 반영되고, 이미 열려 있는 화면은 상단 ↻ 버튼으로 새로 받아옵니다.

## 이 저장소의 규칙

이 저장소는 **공개**입니다. 전화번호·주소·계좌·사업자등록번호·실명 같은 개인정보는 넣지 않습니다.
하위 웹툴도 공개용 사본에서 해당 정보를 마스킹해 두었습니다.
