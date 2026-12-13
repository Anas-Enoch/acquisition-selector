ode = @ODEmodel(
    x_NADPH'(t) = -p_k2*x_ATP(t) + p_k4*(p_N0 - x_NADPH(t)),
    x_ATP'(t) = -p_k1*x_X(t) - p_k2*x_ATP(t) + 2*p_k3*(p_A0 - x_ATP(t))*(p_N0 - x_NADPH(t)),
    x_X'(t) = -p_k1*x_X(t) + p_k2*x_ATP(t),
    y1(t) = c_NADPH * x_NADPH(t),
    y2(t) = c_ATP * x_ATP(t),
    y3(t) = c_X * x_X(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000292	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000292	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
