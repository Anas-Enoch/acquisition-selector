ode = @ODEmodel(
    x_T'(t) = -p_k_1*x_T(t)*x_V(t) - p_mu_T*x_T(t) + p_r*x_T(t) + p_s - p_r*x_T(t)*(x_T(t) + x_T_1(t) + x_T_2(t))/p_T_max,
    x_T_1'(t) = p_k_1*x_T(t)*x_V(t) - p_k_2*x_T_1(t) - p_mu_T*x_T_1(t),
    x_T_2'(t) = p_k_2*x_T_1(t) - p_mu_b*x_T_2(t),
    x_V'(t) = p_N*p_mu_b*x_T_2(t) - p_k_1*x_T(t)*x_V(t) - p_mu_V*x_V(t),
    y1(t) = c_T * x_T(t),
    y2(t) = c_T_1 * x_T_1(t),
    y3(t) = c_T_2 * x_T_2(t),
    y4(t) = c_V * x_V(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000874	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000874	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
