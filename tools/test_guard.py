"""Offline: when guard.py speaks and when it stays silent."""
import importlib.util, os
s = importlib.util.spec_from_file_location("g", os.path.join(os.path.dirname(__file__), "../server/guard.py")); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
st = {}; t = 1_000_000; j = lambda b, x: g.judge(b, st, x)
assert j({"5xx": "a"}, t) == ([], []), "one bad run is silent"
assert j({}, t + 300) == ([], []) and j({}, t + 600) == ([], []) and not st
j({"5xx": "a"}, t); assert j({"5xx": "b"}, t + 300) == (["b"], []), "second run speaks"
assert j({"5xx": "b"}, t + 600) == ([], []), "no repeat"
assert j({"5xx": "b"}, t + 300 + g.REPEAT + 1) == (["b"], []), "repeat after 3 hours"
assert j({}, t) == ([], []); assert j({}, t) == ([], ["b"]) and not st, "over after two good runs"
assert j({"home": "h"}, t) == (["h"], []), "site down speaks at once"
st.clear(); assert j({"paid": "p"}, t) == (["p"], [])
print("ok")
