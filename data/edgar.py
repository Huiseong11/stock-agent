"""SEC EDGAR 클라이언트: 티커 -> 최근 10-Q 목록 -> 본문 HTML 다운로드(디스크 캐시)."""
import os, time, json, pathlib, requests

CACHE = pathlib.Path(os.environ.get("EDGAR_CACHE", "./cache"))
CACHE.mkdir(parents=True, exist_ok=True)
_last = 0.0

def _ua():
    ua = os.environ.get("EDGAR_USER_AGENT")  # 예: "Heesung Cho heesung@example.com"
    if not ua:
        raise SystemExit('환경변수 EDGAR_USER_AGENT="이름 이메일" 을 설정하세요 (SEC 요구사항).')
    return ua

def _get(url, as_json=False):
    global _last
    wait = 0.15 - (time.time() - _last)  # SEC 한도 10 req/s 보다 여유 있게
    if wait > 0:
        time.sleep(wait)
    r = requests.get(url, headers={"User-Agent": _ua()}, timeout=30)
    _last = time.time()
    r.raise_for_status()
    return r.json() if as_json else r.text

def ticker_to_cik(ticker):
    p = CACHE / "company_tickers.json"
    if not p.exists():
        p.write_text(json.dumps(_get("https://www.sec.gov/files/company_tickers.json", True)))
    for row in json.loads(p.read_text()).values():
        if row["ticker"].upper() == ticker.upper():
            return int(row["cik_str"])
    raise ValueError(f"티커 없음: {ticker}")

def list_filings(ticker, form="10-Q", n=2):
    """최신순 n개 반환: [{form, filed, report_date, accession, url}]"""
    cik = ticker_to_cik(ticker)
    sub = _get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", True)
    rec = sub["filings"]["recent"]
    out = []
    for i, f in enumerate(rec["form"]):
        if f == form:
            acc = rec["accessionNumber"][i]
            out.append(dict(
                form=f, filed=rec["filingDate"][i], report_date=rec["reportDate"][i],
                accession=acc,
                url=f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{rec['primaryDocument'][i]}",
            ))
            if len(out) == n:
                break
    return out

def fetch_html(filing):
    p = CACHE / f"{filing['accession']}.html"
    if not p.exists():
        p.write_text(_get(filing["url"]), encoding="utf-8")
    return p.read_text(encoding="utf-8")
