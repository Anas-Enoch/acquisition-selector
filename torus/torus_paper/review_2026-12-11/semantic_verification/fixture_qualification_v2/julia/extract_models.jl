# TORUS semantic verification, block L3-C: write out the model that StructuralIdentifiability.jl constructs.
#
# For every input file this script takes the text of the `ode = @ODEmodel( ... )` block and nothing else,
# evaluates that block in a fresh module, and writes the constructed model's states, parameters, outputs and
# equations as exact polynomials (numerator and denominator; each term as an integer numerator, an integer
# denominator and an exponent vector over the listed generators).
# It calls no identifiability function: the lines after the block (timing, assess_identifiability) are never read
# as code.
#
# usage:  julia extract_models.jl OUT.jsonl FILE.jl [FILE.jl ...]
#
# Written against the source of StructuralIdentifiability.jl v0.5.34 (struct ODE: poly_ring, x_vars, y_vars,
# u_vars, parameters, x_equations, y_equations). Version 2 (amendment A2): same logic as version 1, one local name
# changed. NOT YET EXECUTED: no Julia was available where it was written. Run it with the Julia that ran BM3.

using StructuralIdentifiability
using SHA

const SI = StructuralIdentifiability
const AA = SI.AbstractAlgebra

jstr(s) = "\"" * replace(String(s), "\\" => "\\\\", "\"" => "\\\"", "\n" => "\\n") * "\""
jlist(v) = "[" * join(v, ",") * "]"

# one polynomial as a list of [numerator, denominator, [exponents]] with the coefficient as an exact rational
function poly_terms(p)
    out = String[]
    for (c, e) in zip(AA.coefficients(p), AA.exponent_vectors(p))
        push!(out, "[" * jstr(string(numerator(c))) * "," * jstr(string(denominator(c))) * "," * jlist(string.(e)) * "]")
    end
    return jlist(out)
end

# an equation is a polynomial or a fraction of two polynomials
numden(f) = f isa AA.Generic.FracFieldElem ? (numerator(f), denominator(f)) : (f, one(parent(f)))

function equation(f)
    n, d = numden(f)
    return "{\"num\":" * poly_terms(n) * ",\"den\":" * poly_terms(d) * ",\"text\":" * jstr(string(f)) * "}"
end

function model_block(text)
    m = match(r"ode\s*=\s*@ODEmodel\((?:.|\n)*?\n\)", text)
    m === nothing && error("no @ODEmodel block found")
    return String(m.match)
end

function extract(path)
    text = read(path, String)
    block = model_block(text)
    mod = Module()
    Core.eval(mod, :(using StructuralIdentifiability))
    ode = Core.eval(mod, Meta.parse(block))
    gens = string.(AA.gens(ode.poly_ring))
    eqmap(vars, d) = "{" * join([jstr(string(v)) * ":" * equation(d[v]) for v in vars], ",") * "}"
    return "{" * join([
        "\"file\":" * jstr(basename(path)),
        "\"sha256\":" * jstr(bytes2hex(sha256(text))),
        "\"block_sha256\":" * jstr(bytes2hex(sha256(block))),
        "\"status\":\"ok\"",
        "\"generators\":" * jlist(jstr.(gens)),
        "\"states\":" * jlist(jstr.(string.(ode.x_vars))),
        "\"parameters\":" * jlist(jstr.(string.(ode.parameters))),
        "\"outputs\":" * jlist(jstr.(string.(ode.y_vars))),
        "\"inputs\":" * jlist(jstr.(string.(ode.u_vars))),
        "\"x_equations\":" * eqmap(ode.x_vars, ode.x_equations),
        "\"y_equations\":" * eqmap(ode.y_vars, ode.y_equations),
    ], ",") * "}"
end

function main(args)
    length(args) >= 2 || error("usage: julia extract_models.jl OUT.jsonl FILE.jl [FILE.jl ...]")
    open(args[1], "w") do io
        println(io, "{\"record\":\"environment\",\"julia\":" * jstr(string(VERSION)) *
                    ",\"StructuralIdentifiability\":" * jstr(string(pkgversion(SI))) *
                    ",\"AbstractAlgebra\":" * jstr(string(pkgversion(AA))) *
                    ",\"Nemo\":" * jstr(string(pkgversion(SI.Nemo))) * "}")
        for path in args[2:end]
            line = try
                extract(path)
            catch err
                "{\"file\":" * jstr(basename(path)) * ",\"status\":\"error\",\"error\":" * jstr(sprint(showerror, err)) * "}"
            end
            println(io, line)
        end
    end
    println("wrote ", args[1], " for ", length(args) - 1, " file(s); no identifiability function was called")
end

main(ARGS)
