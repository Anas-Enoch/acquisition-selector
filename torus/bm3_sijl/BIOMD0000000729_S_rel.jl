ode = @ODEmodel(
    x_C'(t) = -p_kd*x_C(t) - p_vd*x_C(t)*x_X(t)/(p_Kd + x_C(t)) + p_vi,
    x_M'(t) = -p_V2*x_M(t)/(p_K2 + x_M(t)) + p_VM1*x_C(t)*(1 - x_M(t))/((p_Kc + x_C(t))*(p_K1 - x_M(t) + 1)),
    x_X'(t) = -p_V4*x_X(t)/(p_K4 + x_X(t)) + p_VM3*x_M(t)*(1 - x_X(t))/(p_K3 - x_X(t) + 1),
    y1(t) = c_C * x_C(t),
    y2(t) = c_M * x_M(t),
    y3(t) = c_X * x_X(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000729	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000729	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
