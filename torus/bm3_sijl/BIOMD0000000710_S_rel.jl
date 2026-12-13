ode = @ODEmodel(
    x_U_H'(t) = p_Metabolite_0_0*p_delta_H - p_delta_H*x_U_H(t) - p_k_I*x_U_H(t)*x_V(t) - p_k_R*x_IFN(t)*x_U_H(t),
    x_U_E'(t) = -p_k_E*x_U_E(t) + p_k_I*x_U_H(t)*x_V(t) - p_q_K*x_K(t)*x_U_E(t),
    x_U_I'(t) = -p_delta_I*x_U_I(t) + p_k_E*x_U_E(t) - p_q_K*x_K(t)*x_U_I(t),
    x_U_R'(t) = -p_delta_R*x_U_R(t) + p_k_R*x_IFN(t)*x_U_H(t),
    x_V'(t) = -p_delta_V*x_V(t) + p_p_V*x_U_I(t),
    x_IFN'(t) = p_a_I*x_U_I(t) - p_delta_IFN*x_IFN(t),
    x_K'(t) = p_Metabolite_6_0*p_delta_K - p_delta_K*x_K(t) + p_phi_K*x_U_I(t),
    y1(t) = c_U_H * x_U_H(t),
    y2(t) = c_U_E * x_U_E(t),
    y3(t) = c_U_I * x_U_I(t),
    y4(t) = c_U_R * x_U_R(t),
    y5(t) = c_V * x_V(t),
    y6(t) = c_IFN * x_IFN(t),
    y7(t) = c_K * x_K(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000710	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000710	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
