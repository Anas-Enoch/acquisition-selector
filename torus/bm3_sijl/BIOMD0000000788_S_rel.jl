ode = @ODEmodel(
    x_C_free'(t) = p_V*p_k_a*x_AD(t) - p_k_12*x_C_free(t) - p_k_el*x_C_free(t) + p_k_off_1*x_RC_A(t) + p_k_off_2*x_RC_B(t) - p_k_on_1*x_C_free(t)*x_R_A(t) - p_k_on_2*x_C_free(t)*x_R_B(t) + p_k_21*x_AP(t)/p_V,
    x_R_A'(t) = -p_k_deg_A*x_R_A(t) + p_k_off_1*x_RC_A(t) + p_k_off_4*x_RC_AB(t) - p_k_on_1*x_C_free(t)*x_R_A(t) - p_k_on_4*x_RC_B(t)*x_R_A(t) + p_k_syn_A,
    x_R_B'(t) = -p_k_deg_B*x_R_B(t) + p_k_off_2*x_RC_B(t) + p_k_off_3*x_RC_AB(t) - p_k_on_2*x_C_free(t)*x_R_B(t) - p_k_on_3*x_RC_A(t)*x_R_B(t) + p_k_syn_B,
    x_RC_A'(t) = p_k_off_4*x_RC_AB(t) + p_k_on_1*x_C_free(t)*x_R_A(t) - p_k_on_3*x_RC_A(t)*x_R_B(t) - x_RC_A(t)*(p_k_int_A + p_k_off_1),
    x_RC_B'(t) = p_k_off_3*x_RC_AB(t) + p_k_on_2*x_C_free(t)*x_R_B(t) - p_k_on_4*x_RC_B(t)*x_R_A(t) - x_RC_B(t)*(p_k_int_B + p_k_off_2),
    x_RC_AB'(t) = p_k_on_3*x_RC_A(t)*x_R_B(t) + p_k_on_4*x_RC_B(t)*x_R_A(t) - x_RC_AB(t)*(p_k_int_AB + p_k_off_3 + p_k_off_4),
    x_AP'(t) = p_V*p_k_12*x_C_free(t) - p_k_21*x_AP(t),
    x_AD'(t) = -p_k_a*x_AD(t),
    y1(t) = c_C_free * x_C_free(t),
    y2(t) = c_R_A * x_R_A(t),
    y3(t) = c_R_B * x_R_B(t),
    y4(t) = c_RC_A * x_RC_A(t),
    y5(t) = c_RC_B * x_RC_B(t),
    y6(t) = c_RC_AB * x_RC_AB(t),
    y7(t) = c_AP * x_AP(t),
    y8(t) = c_AD * x_AD(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000788	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000788	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
