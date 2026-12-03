import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data.edgar import list_filings, fetch_html
from data.extract import extract_risk_factors
from tools.diff import compare, to_markdown

out = pathlib.Path("out"); out.mkdir(exist_ok=True)
for t in sys.argv[1:] or ["AAPL"]:
    new_f, old_f = list_filings(t, "10-Q", 2)
    (np_, nn), (op_, on) = [extract_risk_factors(fetch_html(f)) for f in (new_f, old_f)]
    print(f"[{t}] 최신 문단 {len(np_)}개, 이전 문단 {len(op_)}개")
    md = to_markdown(t, old_f, new_f, compare(op_, np_), [n for n in (nn, on) if n])
    (out / f"{t}_risk_diff.md").write_text(md, encoding="utf-8")
