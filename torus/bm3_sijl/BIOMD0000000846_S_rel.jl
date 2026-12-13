ode = @ODEmodel(
    x_S'(t) = -p_phi_tilde*x_S(t)*x_V_C(t) + p_r*x_S(t)*(1 - (x_C(t) + x_S(t))/p_K) - x_S(t)/24,
    x_C'(t) = p_phi_tilde*x_S(t)*x_V_C(t) + p_r_tilde*x_C(t)*(1 - (x_C(t) + x_S(t))/p_K) - x_C(t)/20,
    x_V_C'(t) = p_alpha*x_C(t) - p_mu*x_V_C(t) - p_phi_tilde*x_S(t)*x_V_C(t),
    y1(t) = c_S * x_S(t),
    y2(t) = c_C * x_C(t),
    y3(t) = c_V_C * x_V_C(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000846	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000846	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
