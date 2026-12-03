import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data.extract import extract_risk_factors
from tools.diff import compare

def doc(paras):
    body = "".join(f"<div><span>{p}</span></div>" for p in paras)
    toc = "<div>Item 1A. Risk Factors</div><div>Item 2. Unregistered Sales</div>"
    return f"<html><body>{toc}<div>Item 1. Legal Proceedings</div><div>x</div><div>12</div>" \
           f"<div>Item&#160;1A.&#160;Risk Factors</div>{body}<div>Item 2. Unregistered Sales of Equity</div><div>other</div></body></html>"

filler = "Our business depends on supply chain stability and component availability across regions. " * 8
f2 = "Currency fluctuations and interest rate changes may reduce reported earnings in foreign markets. " * 8
f3 = "Cybersecurity incidents could disrupt operations, expose customer data and invite litigation. " * 8
A = [f"Risk one. {filler}", "The Company faces tariff exposure. Tariffs may raise costs materially.",
     f"Legacy risk about a discontinued product line. {f2}"]
B = [f"Risk one. {filler}", "The Company faces tariff exposure. Tariffs may raise costs materially. New export controls may restrict sales in China.",
     f"Brand new risk about generative AI regulation and liability. {f3}"]

pa, na = extract_risk_factors(doc(A)); pb, nb = extract_risk_factors(doc(B))
assert len(pa) == 3 and len(pb) == 3, (len(pa), len(pb))   # 목차 건너뛰고 본문 선택
assert pa[0].startswith("Risk one")
d = compare(pa, pb)
print({k: len(v) for k, v in d.items()})
assert len(d["added"]) == 1 and "generative AI" in d["added"][0]
assert len(d["removed"]) == 1 and "Legacy" in d["removed"][0]
assert len(d["modified"]) == 1 and "export controls" in d["modified"][0]["added"][0]
assert extract_risk_factors("<html><body><div>nothing</div></body></html>")[1]
print("ALL OK")
