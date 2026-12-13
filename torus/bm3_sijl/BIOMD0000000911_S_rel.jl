ode = @ODEmodel(
    x_M'(t) = -p_alpha*x_M(t)*x_N(t) + p_q + p_r*x_M(t)*(1 - x_M(t)/p_k1),
    x_N'(t) = p_beta*x_N(t)*x_Z(t) - p_d1*x_N(t),
    x_Z'(t) = -p_beta*x_N(t)*x_Z(t) - p_d2*x_Z(t) + p_s*x_Z(t)*(1 - x_Z(t)/p_k2),
    y1(t) = c_M * x_M(t),
    y2(t) = c_N * x_N(t),
    y3(t) = c_Z * x_Z(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000911	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000911	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
