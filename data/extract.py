"""10-Q/10-K HTML에서 'Item 1A. Risk Factors' 섹션을 문단 리스트로 추출."""
import re
from bs4 import BeautifulSoup

START = re.compile(r"^item\s*1a\s*[\.\:\-—–]?\s*risk\s*factors", re.I)
# 10-Q: Item 2~6 / 10-K: Item 1B~ 가 다음 섹션
END = re.compile(r"^item\s*(1b|1c|2|3|4|5|6)\b\s*[\.\:\-—–]?", re.I)
BLOCKS = ("p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6")

def html_to_paragraphs(html):
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style"]):
        t.decompose()
    paras = []
    for el in soup.find_all(BLOCKS):
        if el.find(BLOCKS):  # 가장 안쪽 블록만 (중복 방지)
            continue
        txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True).replace("\xa0", " ")).strip()
        if txt and not re.fullmatch(r"\d{1,3}", txt):  # 쪽번호 제거
            paras.append(txt)
    return paras

def extract_risk_factors(html):
    """returns (paragraphs, note). 섹션이 짧거나 못 찾으면 note에 이유를 남김."""
    paras = html_to_paragraphs(html)
    starts = [i for i, p in enumerate(paras) if START.match(p)]
    if not starts:
        return [], "Item 1A 제목을 찾지 못함"
    best = []
    for s in starts:  # 목차의 Item 1A는 곧바로 다음 Item이 와서 매우 짧음 -> 가장 긴 후보 선택
        e = next((j for j in range(s + 1, len(paras)) if END.match(paras[j])), len(paras))
        if sum(map(len, paras[s + 1:e])) > sum(map(len, best)):
            best = paras[s + 1:e]
    note = ""
    if sum(map(len, best)) < 1500:
        note = "리스크 요인이 짧음 (예: '10-K 대비 변경 없음' 참조형 10-Q일 가능성)"
    return best, note
