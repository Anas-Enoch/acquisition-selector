ode = @ODEmodel(
    x_S1'(t) = -p_k1*x_S1(t)*x_S2(t) + p_k2*x_S3(t) + p_k3*x_S3(t),
    x_S2'(t) = -p_k1*x_S1(t)*x_S2(t) + p_k2*x_S3(t) + p_k6*x_S6(t),
    x_S3'(t) = p_k1*x_S1(t)*x_S2(t) - p_k2*x_S3(t) - p_k3*x_S3(t),
    x_S4'(t) = -p_k4*x_S4(t)*x_S5(t) + p_k5*x_S6(t) + p_k6*x_S6(t),
    x_S5'(t) = p_k3*x_S3(t) - p_k4*x_S4(t)*x_S5(t) + p_k5*x_S6(t),
    x_S6'(t) = p_k4*x_S4(t)*x_S5(t) - p_k5*x_S6(t) - p_k6*x_S6(t),
    y1(t) = c_S1 * x_S1(t),
    y2(t) = c_S2 * x_S2(t),
    y3(t) = c_S3 * x_S3(t),
    y4(t) = c_S4 * x_S4(t),
    y5(t) = c_S5 * x_S5(t),
    y6(t) = c_S6 * x_S6(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000487	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000487	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
