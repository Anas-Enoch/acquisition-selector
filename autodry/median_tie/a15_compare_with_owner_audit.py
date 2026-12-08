"""Compare my expanded intervals with the 21 values pasted by the owner from his 1e-12 absolute-tolerance run (ten decimals).
python3 -I a15_... <posthoc_tie_conventions.csv>"""
import sys, re, io, pandas as pd, numpy as np
PASTE = """DAmP  10|D03,0.0096518780,0.0284983442
DAmP  1|B12,0.0370080375,0.0761686448
DAmP  1|D09,0.0593907750,0.1278985458
DAmP  1|E03,0.0096070063,0.0228852196
DAmP  2|B09,0.0283250941,0.0648986361
DAmP  3|C01,0.0067431046,0.0205435125
DAmP  3|F02,0.0272199610,0.0671660297
DAmP  8|E07,0.0215829645,0.0459290581
DAmP  9|B05,0.0264499230,0.0665177811
KO  16|F02,0.0212214834,0.0315658147
KO  20|B01,0.1795070219,0.2180979717
KO  25|B09,0.0692751750,0.1390493841
KO  26|C09,0.2503121620,0.2927532224
KO  36|B09,0.0472198057,0.0752948060
KO  36|E01,0.1746265742,0.2499176023
KO  36|G02,0.3178080291,0.4468682953
KO  37|F02,0.0179489079,0.0236632863
KO  50|D04,0.4736455802,0.6083176108
KO  70|C12,0.0107667927,0.0229250774
KO  72|H06,0.0555050946,0.1022765407
KO Mix 1|H02,0.0129214244,0.0202119102"""
o = pd.read_csv(io.StringIO(PASTE), names=["id", "lo", "hi"]); o["well"] = o.id.map(lambda s: re.sub(r"\s+", " ", s).replace("|", " / "))
m = pd.read_csv(sys.argv[1]).merge(o, on="well", how="outer", indicator=True); print("merge:", m._merge.value_counts().to_dict())
pd.set_option("display.width", 250)
for lab in ("ties_excluded", "abs1e-12"):
    dlo = (m[lab + "_lo"].round(10) - m.lo).abs(); dhi = (m[lab + "_hi"].round(10) - m.hi).abs()
    print(f"{lab}: endpoints equal at ten decimals: lower {int((dlo < 5e-11).sum())}/21, upper {int((dhi < 5e-11).sum())}/21; max abs diff lower {dlo.max():.2e}, upper {dhi.max():.2e}; max rel diff {max((dlo / m.lo).max(), (dhi / m.hi).max()):.2e}")
m["d_lo"] = m["ties_excluded_lo"] - m.lo; m["d_hi"] = m["ties_excluded_hi"] - m.hi
print(m[["well", "name", "lo", "ties_excluded_lo", "d_lo", "hi", "ties_excluded_hi", "d_hi"]].to_string(index=False, float_format=lambda x: f"{x:.10f}" if abs(x) > 1e-6 else f"{x:.1e}"))
cls = lambda lo, hi: "robust" if lo >= 0.01 else ("borderline" if hi >= 0.01 else "hit")
print("owner's values:", pd.Series([cls(a, b) for a, b in zip(m.lo, m.hi)]).value_counts().to_dict(), "| borderline:", list(m[(m.lo < 0.01)].name))
