ode = @ODEmodel(
    x_P'(t) = -p_k1*x_N(t)*x_P(t) - 2*p_k2*(x_P(t))^(2) + p_k_1*x_N(t),
    x_N'(t) = p_k2*(x_P(t))^(2) - p_k3*x_N(t) - p_k_2*(x_N(t))^(2),
    y1(t) = c_P * x_P(t),
    y2(t) = c_N * x_N(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000973	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000973	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
