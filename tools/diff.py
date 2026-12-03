"""두 문단 리스트 비교: 신규 / 삭제 / 수정(문장 단위 변경)."""
import re, difflib

def _norm(s):
    return re.sub(r"\s+", " ", s.lower()).strip()

def _sents(p):
    return [s.strip() for s in re.split(r"(?<=[\.\?\!])\s+(?=[A-Z“\"(])", p) if s.strip()]

def compare(old, new, same=0.97, similar=0.55):
    on, nn = [_norm(p) for p in old], [_norm(p) for p in new]
    used, added, modified = set(), [], []
    for j, n in enumerate(nn):
        best, bi = 0.0, -1
        for i, o in enumerate(on):
            if i in used:
                continue
            sm = difflib.SequenceMatcher(None, o, n, autojunk=False)
            if sm.real_quick_ratio() < similar or sm.quick_ratio() < similar:
                continue
            r = sm.ratio()
            if r > best:
                best, bi = r, i
        if best >= same:
            used.add(bi)
        elif best >= similar:
            used.add(bi)
            os_, ns_ = _sents(old[bi]), _sents(new[j])
            on_s = {_norm(s) for s in os_}; nn_s = {_norm(s) for s in ns_}
            modified.append(dict(
                added=[s for s in ns_ if _norm(s) not in on_s],
                removed=[s for s in os_ if _norm(s) not in nn_s],
                ratio=round(best, 2)))
        else:
            added.append(new[j])
    removed = [old[i] for i in range(len(old)) if i not in used]
    modified = [m for m in modified if m["added"] or m["removed"]]
    return dict(added=added, removed=removed, modified=modified)

def to_markdown(ticker, old_f, new_f, diff, notes=()):
    q = lambda t: "> " + t.replace("\n", " ")
    L = [f"# {ticker} 리스크 요인 변화",
         f"- 이전: {old_f['form']} 보고기간 {old_f['report_date']} (제출 {old_f['filed']}) {old_f['url']}",
         f"- 최신: {new_f['form']} 보고기간 {new_f['report_date']} (제출 {new_f['filed']}) {new_f['url']}"]
    L += [f"- ⚠️ {n}" for n in notes]
    L.append(f"\n신규 문단 {len(diff['added'])} / 삭제 문단 {len(diff['removed'])} / 수정 문단 {len(diff['modified'])}\n")
    if diff["added"]:
        L.append("## 새로 생긴 문단")
        L += [q(p) + "\n" for p in diff["added"]]
    if diff["removed"]:
        L.append("## 빠진 문단")
        L += [q(p) + "\n" for p in diff["removed"]]
    if diff["modified"]:
        L.append("## 바뀐 문장")
        for m in diff["modified"]:
            L += [f"- (유사도 {m['ratio']})"]
            L += ["  - 추가: " + s for s in m["added"]] + ["  - 삭제: " + s for s in m["removed"]]
    return "\n".join(L)
