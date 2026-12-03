# stock-agent

미국 주식 질문에 도구를 골라 답하는 대화형 Agent. 강화 기능: 지난 공시 대비 변화 비교.

## 구조
- `app.py` Streamlit 화면
- `agent.py` Agent 루프
- `tools/` Agent가 부르는 도구 (`diff.py` = 공시 변화 비교)
- `data/` EDGAR 등 데이터 수집·추출
- `alerts/` 나중에: 규칙 기반 감지 + 알림
- `scripts/` 단독 실행 스크립트

## 공시 변화 비교 실행
```
EDGAR_USER_AGENT="이름 이메일" python scripts/run_diff.py AAPL
```
