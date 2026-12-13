ode = @ODEmodel(
    x_C'(t) = p_k_off*x_RC(t) - p_k_on*x_C(t)*x_R(t) - x_C(t)*(p_k_el + p_k_pt) + p_k_tp*x_A_T(t)/p_V_c,
    x_A_T'(t) = p_V_c*p_k_pt*x_C(t) - p_k_tp*x_A_T(t),
    x_R'(t) = -p_k_deg*x_R(t) + p_k_off*x_RC(t) - p_k_on*x_C(t)*x_R(t) + p_k_syn,
    x_RC'(t) = p_k_on*x_C(t)*x_R(t) - x_RC(t)*(p_k_int + p_k_off),
    y1(t) = c_C * x_C(t),
    y2(t) = c_A_T * x_A_T(t),
    y3(t) = c_R * x_R(t),
    y4(t) = c_RC * x_RC(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000765	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000765	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
