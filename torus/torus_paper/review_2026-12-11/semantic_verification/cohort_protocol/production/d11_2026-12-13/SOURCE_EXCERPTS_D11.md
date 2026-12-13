# Source excerpts for independent inspection (D11 amendment, item 2)

Exact lines copied by code from the frozen files. Line numbers are those of the files. The files are on the owner's Mac:
- harness v3: `torus_paper/review_2026-12-11/semantic_verification/fixture_qualification_v3/harness/`;
- engine v4.3: `lie/biomodels_torus.py` (identical copy at `torus/lie/biomodels_torus.py`);
- driver v1.1: `torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/driver_v1_1/impl/`.

| File | SHA-256 | Frozen manifest entry |
| --- | --- | --- |
| `harness/sv_contract.py` | `f6c7bc0fb2708ced4bcd9120926c18358eca2d99023e85b5dd91fb78f7700df3` | HARNESS_v3.sha256 (`2e05529c…`): equal |
| `harness/sv_core.py` | `9fdf534f4d96dc3dc404eacf1967ba49611ecae388af28d9c3f6b5df858fe2a7` | HARNESS_v3.sha256 (`2e05529c…`): equal |
| `harness/run_qualification_v3.py` | `0d01b8b42efbf414a57e88f7476a57f9fe34c71dd2280d18889e9ce4841f40b7` | HARNESS_v3.sha256 (`2e05529c…`): equal |
| `engine v4.3 (lie/biomodels_torus.py)` | `f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35` | bindings pin / engine record |
| `driver v1.1 drv_components.py` | `b50bb873a7c004e42e331f038030c3da556eac989461a4e7f9aeaa5cf89afafd` | driver v1.1 pre-run manifest |

## A. Manifest: how an exponent parameter is recognised

### `harness/sv_contract.py` lines 24–45

`exponent_names` (line 33) is the union of the harness reader's per-reaction exponent names. The symbol list (lines 40–41) names local parameters `reactionId::localId`.

```python
  24          return "S-P"
  25      return "P-S" if any(d in info["species"] for d in deps) else "P-P"
  26  
  27  
  28  def manifest(info, md, jl_roles=None, drop_ia=()):
  29      """Rows keyed by symbol. `drop_ia` removes initial-assignment records on the SBML side (mutation 11 only)."""
  30      kept = {r["id"] for r in md["rxns"]}
  31      used = {md["names"][s] for s in md.get("used", set()) if s in md["names"]}
  32      fixed = set(md.get("fixed_exponent_params", []))
  33      exponent_names = set().union(*[set(info["reactions"][r]["exponent_names"]) for r in kept]) if kept else set()
  34      changed = {s for r in kept for s in info["reactions"][r]["net"]}
  35      removed = [r for r in info["reactions"] if r not in kept]
  36      in_removed = set().union(*[set(info["reactions"][r]["names"]) | set(info["reactions"][r]["net"]) for r in removed]) if removed else set()
  37      in_kept = set().union(*[set(info["reactions"][r]["names"]) | set(info["reactions"][r]["net"]) for r in kept]) if kept else set()
  38      # a compartment also enters the analysed system through the division by V_i in Eq. (1)
  39      vol_comps = {info["species"][s]["comp"] for s in md["dyn"] if not info["species"][s]["hosu"]}
  40      symbols = list(info["species"]) + list(info["params"]) + list(info["comps"]) + \
  41          [f"{rid}::{lid}" for rid, r in info["reactions"].items() for lid in r["locals"]]
  42      unknown = {n for n in used if not md["kinds"].get(n) == "compartment"} | set(md["dyn"])
  43      rows = {}
  44      for n in symbols:
  45          role = "species" if n in info["species"] else "compartment" if n in info["comps"] else "local parameter" if "::" in n else "parameter"
```

### `harness/sv_contract.py` lines 72–80

A symbol that TORUS fixed is CONFORMING only if its name is in `exponent_names` (line 76); otherwise INCONSISTENT with the reason recorded in all 346 rows (line 79).

```python
  72                  row.update(transformation="preserved", provision="K2", verdict="CONFORMING")
  73              else:
  74                  row.update(transformation="preserved", verdict="UNDOCUMENTED", why="a state that no kept reaction changes; 'dynamic species' is not defined in the text")
  75          elif t == "fixed number":
  76              if n in exponent_names:
  77                  row.update(transformation="fixed", provision="K4", verdict="CONFORMING")
  78              else:
  79                  row.update(transformation="fixed", verdict="INCONSISTENT", why="fixed, but it occurs in no exponent (K4, K6)")
  80          elif t == "substituted expression":
```

### `harness/sv_core.py` lines 49–59

The harness reader collects bare MathML names (`ast.getName()`, line 55) inside power exponents of the raw kinetic law. It does not expand function definitions and does not follow assignment rules.

```python
  49  def _exponent_names(ast, out, inexp=False):
  50      """Names that occur inside the exponent of a power, by a plain walk of the MathML tree."""
  51      if ast is None:
  52          return out
  53      t = ast.getType()
  54      if t == libsbml.AST_NAME and inexp:
  55          out.add(ast.getName())
  56      power = t in (libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER)
  57      for i in range(ast.getNumChildren()):
  58          _exponent_names(ast.getChild(i), out, inexp or (power and i == 1))
  59      return out
```

### `harness/sv_core.py` lines 62–63

`sbml_info` reads the file as written: no conversion is applied before the per-reaction exponent names are taken (line 88 below).

```python
  62  def sbml_info(path):
  63      doc = libsbml.readSBMLFromFile(path); m = doc.getModel()
```

### `harness/sv_core.py` lines 85–89

Per-reaction record: `exponent_names` from the raw kinetic-law math.

```python
  85          lps = [kl.getLocalParameter(i) for i in range(kl.getNumLocalParameters())] if m.getLevel() >= 3 else \
  86                [kl.getParameter(i) for i in range(kl.getNumParameters())]
  87          info["reactions"][r.getId()] = dict(net={k: v for k, v in net.items() if v}, locals={lp.getId(): lp.getValue() for lp in lps},
  88              names=sorted(_names(kl.getMath(), set())), exponent_names=sorted(_exponent_names(kl.getMath(), set())),
  89              formula=libsbml.formulaToL3String(kl.getMath()))
```

## B. Engine v4.3: what TORUS actually fixes

### `engine v4.3 (lie/biomodels_torus.py)` lines 202–203

Function definitions are expanded by libSBML before the kinetic laws are read (provision K1).

```python
 202      for conv in ("expandFunctionDefinitions", "expandInitialAssignments"):
 203          props = libsbml.ConversionProperties(); props.addOption(conv, True); doc.convert(props)
```

### `engine v4.3 (lie/biomodels_torus.py)` lines 250–258

Assignment-rule variables are substituted by their rule expressions (K1).

```python
 250      def resolve_global(name, stack=()):
 251          if name in assign:
 252              if name in stack:
 253                  raise Unsupported("cyclic assignment rules")
 254              if name not in cache:
 255                  cache[name] = ast2sym(assign[name], lambda n: resolve_global(n, stack + (name,)), fdefs)
 256              return cache[name]
 257          if name in rids:
 258              raise Unsupported("reaction id used in math")
```

### `engine v4.3 (lie/biomodels_torus.py)` lines 266–273

Local parameters are kept distinct, under the scoped name `reactionId::localId` (K1).

```python
 266          if kl is None or not kl.isSetMath():
 267              raise Unsupported("reaction without kinetic law")
 268          local = {}
 269          lps = [kl.getLocalParameter(i) for i in range(kl.getNumLocalParameters())] if m.getLevel() >= 3 else \
 270                [kl.getParameter(i) for i in range(kl.getNumParameters())]
 271          for lp in lps:
 272              key = f"{r.getId()}::{lp.getId()}"; local[lp.getId()] = key
 273              values[key] = lp.getValue() if lp.isSetValue() else float("nan")
```

### `engine v4.3 (lie/biomodels_torus.py)` lines 311–326

Fixed set: every free symbol in the exponent of a power with a non-numeric base, in the expanded rate expressions of active reactions (K4).

```python
 311      ex = set()
 312      for r in md['rxns']:
 313          for p in r['expr'].atoms(sp.Pow):
 314              if not p.base.is_number:
 315                  ex |= {s for s in p.exp.free_symbols if s != TIME}
 316      subs = {}
 317      for s in ex:
 318          nm = md['names'].get(s)
 319          v = md['values'].get(nm, float("nan")) if nm else float("nan")
 320          if not math.isfinite(v):
 321              raise Unsupported("symbolic exponent without value")
 322          subs[s] = sp.nsimplify(v, rational=True) if abs(v) < 1e6 else sp.Float(v)
 323      if subs:
 324          for r in md['rxns']:
 325              r['expr'] = r['expr'].xreplace(subs)
 326      md['fixed_exponent_params'] = sorted(md['names'][s] for s in subs)
```

## C. Layer 1 and L3-F: configurations and tolerance (D11 D2)

### `harness/sv_core.py` lines 11–11

Tolerance constants and the sampling seed.

```python
  11  REL, BAND, MINPTS, SEED = 1e-9, 1e-6, 8, 20261212
```

### `harness/sv_core.py` lines 28–36

Shared comparison rule.

```python
  28  def close(a, b, scale):
  29      """Tolerance of v0.3 section 4.2: one scale in the quantity's own units; an all-zero scale demands exact zeros."""
  30      if a is None or b is None or not (math.isfinite(a) and math.isfinite(b)):
  31          return None
  32      if scale == 0:
  33          return "pass" if a == 0 and b == 0 else "discrepancy"
  34      d = abs(a - b)
  35      return "pass" if d <= REL * scale else "band" if d <= BAND * scale else "discrepancy"
  36  
```

### `harness/sv_core.py` lines 108–133

Sampled symbols and configurations. `fixed` excludes symbols from sampling; the tag seeds the generator.

```python
 108  def sampled_symbols(info, fixed, with_locals=False):
 109      out = [s for s in info["species"] if s not in info["rules"]]
 110      out += [p for p in info["params"] if p not in info["rules"] and p not in fixed]
 111      if with_locals:
 112          out += [f"{rid}::{lid}" for rid, r in info["reactions"].items() for lid in r["locals"]]
 113      return out
 114  
 115  
 116  def points(tag, info, names, n_each=4, targeted=(), times=(0.0,)):
 117      """12 positive points in three families, then the targeted points; deterministic in the file tag and SEED."""
 118      rng = random.Random(int(hashlib.sha256(f"{tag}|{SEED}".encode()).hexdigest(), 16))
 119      base = {n: model_value(info, n) for n in names}
 120      pts = []
 121      for fam in ("unit", "model", "wide"):
 122          for _ in range(n_each):
 123              p = {}
 124              for n in names:
 125                  b = abs(base[n]) if (base[n] is not None and math.isfinite(base[n]) and not base[n] == 0) else 1.0
 126                  p[n] = math.exp(rng.uniform(-1, 1)) if fam == "unit" else b * math.exp(rng.uniform(-1, 1)) if fam == "model" \
 127                      else math.exp(rng.uniform(-3, 3))
 128              pts.append((fam, p))
 129      for k, t in enumerate(targeted):
 130          p = {n: (base[n] if base[n] is not None else 1.0) for n in names}; p.update({a: b for a, b in t.items() if a in p})
 131          pts.append((f"targeted{k}", p))
 132      return [(fam, p, t) for fam, p in pts for t in times]
 133  
```

### `harness/sv_core.py` lines 539–544

Layer 1: the tag defaults to the model file name; TORUS's fixed exponent parameters are excluded from sampling.

```python
 539          TS = TermScale(path, info)
 540      except Exception as e:
 541          TS = None; out["notes"].append(f"term scale unavailable: {type(e).__name__}")
 542      fixed = list(fixed) or list(md.get("fixed_exponent_params", []))
 543      names = sampled_symbols(info, fixed, with_locals)
 544      pts = points(tag, info, names, targeted=targeted, times=times)
```

### `harness/run_qualification_v3.py` lines 276–302

L3-F (`numeric`): sampled symbols with `fixed = []` (exponent parameters are sampled); tag `file|julia`; a comparison outside `pass`, band included, counts as bad.

```python
 276  def numeric(view, MAP, info, md, path, tag):
 277      inv = {}
 278      for role in ("states", "parameters", "gains"):
 279          for sid, j in MAP[role]:
 280              if j in inv and not inv[j] == sid:
 281                  return "PARTIAL", None
 282              inv[j] = sid
 283      S = {str(x) for e in view["rhs"].values() for x in e.free_symbols}
 284      if not S <= set(inv) or not set(view["rhs"]) <= set(inv):
 285          return "PARTIAL", None
 286      names = sv.sampled_symbols(info, []); st = dict(ok=0, bad=0)
 287      refs = [sv.RoadRunnerSide(path, info), sv.CopasiSide(path, info)]
 288      for fam, cfg, t in sv.points(tag, info, names):
 289          sub = {sp.Symbol(j, positive=True): cfg.get(sid, sv.model_value(info, sid)) for j, sid in inv.items()}
 290          for R in refs:
 291              R.set(cfg, t); rd = R.ddt(md["dyn"])
 292              ds = sv.deriv_scales(info, [r["id"] for r in md["rxns"]], md["dyn"], R.rates(), [R])
 293              for j, e in view["rhs"].items():
 294                  sid = inv[j]
 295                  if sid not in rd:
 296                      st["bad"] += 1; continue
 297                  try:
 298                      jv = float(e.xreplace(sub))
 299                  except Exception:
 300                      st["bad"] += 1; continue
 301                  st["ok" if sv.close(jv, rd[sid], ds[sid]) == "pass" else "bad"] += 1
 302      return ("PASS" if st["bad"] == 0 and st["ok"] > 0 else "FAIL"), st
```

### `driver v1.1 drv_components.py` lines 121–125

Production call of Layer 1: default tag, no targeted points.

```python
 121      def layer1(self, eng, path):
 122          wd = tempfile.mkdtemp(prefix="drv_l1_")
 123          r = self.sv.run_layer1(self.E[eng], path, wd, xreader=self.XR)
 124          info = self.sv.sbml_info(path)
 125          return layer1_payload(jround(r), bool(info["ia"]))
```

### `harness/run_qualification_v3.py` lines 343–343

The L3-F call: the configuration tag is the comparator file name with `|julia`, not the model file name used by Layer 1.

```python
 343          out["L3-F"], out["L3-F counts"] = numeric(J, MAP, info, md, path, c["file"] + "|julia") if fwd is not None and not unmapped else ("PARTIAL", None)
```
