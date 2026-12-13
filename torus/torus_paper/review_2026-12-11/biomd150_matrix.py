"""BIOMD 150: species, stoichiometric matrix, rank and full rate laws as engine v4.4 reads them from the SBML file."""
import sys, sympy as sp
sys.path.insert(0, "/home/claude/torus_review_check/probe")
import steady_probe as P
E = P.engine(sys.argv[1]); md = E.load(sys.argv[2]); E.fix_exponents(md); st = P.structure(md)
print("model:", md['name']); print("species rows:", st['rows']); print("reactions:", [r['id'] for r in md['rxns']])
for sid, row in zip(st['rows'], st['N']): print(f"  {sid:>16}: {[str(x) for x in row]}")
print("rank N =", st['rank'], "| reactions =", len(md['rxns']), "| dim ker N =", len(md['rxns']) - st['rank'], "| blocked:", [md['rxns'][k]['id'] for k in st['blocked']])
nm = md['names']
for r in md['rxns']:
    e = r['expr'].xreplace({s: sp.Symbol(nm[s].replace('::', '.')) for s in r['expr'].free_symbols if s in nm})
    print(f"  v[{r['id']}] = {sp.factor(e)}")
print("compartment 'geometry' size:", md['values'].get('geometry'))
