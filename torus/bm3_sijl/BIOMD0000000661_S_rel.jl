ode = @ODEmodel(
    x_T'(t) = -p_k1*x_Lm(t)*x_RT(t)*x_T(t)*x_m(t),
    x_LT'(t) = p_k2*x_T(t)*x_m(t) - p_k5*x_LT(t)*x_Rm(t)*x_T(t)*x_m(t) - x_LT(t)*(p_k3 + p_k4),
    x_RT'(t) = p_k6 - p_k7*x_RT(t) - p_k8*x_RT(t)*x_SL(t),
    x_m'(t) = -p_k1*x_LT(t)*x_Rm(t)*x_T(t)*x_m(t),
    x_Lm'(t) = p_k10 - p_k5*x_Lm(t)*x_RT(t)*x_T(t)*x_m(t) - x_Lm(t)*(p_k3 + p_k4),
    x_Rm'(t) = p_k6 - p_k7*x_Rm(t) - p_k8*x_Rm(t)*x_SL(t),
    x_SL'(t) = -p_k11*x_SL(t) + p_k3*(x_LT(t)*x_T(t) + x_Lm(t)*x_m(t)) - p_k9*x_SL(t)*(x_RT(t)*x_T(t) + x_Rm(t)*x_m(t)),
    y1(t) = c_T * x_T(t),
    y2(t) = c_LT * x_LT(t),
    y3(t) = c_RT * x_RT(t),
    y4(t) = c_m * x_m(t),
    y5(t) = c_Lm * x_Lm(t),
    y6(t) = c_Rm * x_Rm(t),
    y7(t) = c_SL * x_SL(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000661	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000661	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
