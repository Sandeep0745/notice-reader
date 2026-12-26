"""The heading repairs of Phases 10 and 13 on the 50 test notices: today's engine against the engine of Phase 9, same readings. Neither had seen these pages. Run: python old_new.py"""
import json, pathlib, sys
import score13 as Z
A = json.loads((Z.H / "test4_app.json").read_text(encoding="utf-8")); O = dict(Z.parts(A)); new, old = (O[k] for k in O if k.startswith(("the app", "engine of"))); D = {w: Z.S.total(o, "html")[1] for w, o in (("new", new), ("old", old))}; U = {w: {n for n in Z.P if Z.usable.usable(D[w][n])} for w in D}
a, b = U["new"] - U["old"], U["old"] - U["new"]; print(f"fully usable: {len(U['new'])} with the repairs, {len(U['old'])} before; only with them {sorted(a)}, only before {sorted(b)}, sign test p = {Z.usable.sign_test(len(a), len(b)):.2g}")
T = {w: {n for n in Z.P if D[w][n].get("title_right")} for w in D}; print(f"titles: {len(T['new'])} and {len(T['old'])} of 45; only with the repairs {len(T['new'] - T['old'])}, only before {len(T['old'] - T['new'])}, p = {Z.usable.sign_test(len(T['new'] - T['old']), len(T['old'] - T['new'])):.2g}")
