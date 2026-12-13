ode = @ODEmodel(
    x_S'(t) = p_k1 - p_k2*x_S(t),
    x_ES'(t) = -p_k1 + p_k2*x_S(t),
    y1(t) = c_S * x_S(t),
    y2(t) = c_ES * x_ES(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000484	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000484	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
