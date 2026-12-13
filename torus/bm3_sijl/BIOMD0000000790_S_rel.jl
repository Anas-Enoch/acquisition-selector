ode = @ODEmodel(
    x_T_1'(t) = p_a*x_T_1(t)*(-p_b*x_T_1(t) + 1) - p_beta*x_E_2_Adaptive(t)*x_T_1(t) - p_mu*x_E_1_Innate(t)*x_T_1(t) - p_nu*x_T_1(t)*x_T_2(t),
    x_T_2'(t) = p_a*p_p*x_T_2(t)*(-p_b*x_T_2(t) + 1) - p_mu*p_q*x_E_1_Innate(t)*x_T_2(t) - p_nu*p_r*x_T_1(t)*x_T_2(t),
    x_E_1_Innate'(t) = p_c_1 - p_c_2*x_E_1_Innate(t) - p_c_3*x_E_1_Innate(t)*(x_T_1(t) + x_T_2(t)) + p_c_4*x_E_1_Innate(t)*(p_s*x_T_2(t) + x_T_1(t))/(p_c_5 + x_T_1(t) + x_T_2(t)),
    x_E_2_Adaptive'(t) = p_d_1*x_E_1_Innate(t)*x_T_1(t) - p_d_2*x_E_2_Adaptive(t)*x_T_1(t) - p_d_3*x_E_2_Adaptive(t),
    y1(t) = c_T_1 * x_T_1(t),
    y2(t) = c_T_2 * x_T_2(t),
    y3(t) = c_E_1_Innate * x_E_1_Innate(t),
    y4(t) = c_E_2_Adaptive * x_E_2_Adaptive(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000790	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000790	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
