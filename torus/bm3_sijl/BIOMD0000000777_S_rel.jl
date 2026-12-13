ode = @ODEmodel(
    x_M_Tumor_Cells'(t) = -p_alpha_1*x_M_Tumor_Cells(t)*x_N_CTL(t) - p_mu_1*x_M_Tumor_Cells(t) + p_r_1*x_M_Tumor_Cells(t)*(1 - x_M_Tumor_Cells(t)/p_k_1),
    x_N_CTL'(t) = -p_alpha_2*x_M_Tumor_Cells(t)*x_N_CTL(t) - p_d_1*x_N_CTL(t) + p_mu_2*x_N_CTL(t)*x_Z_THL(t),
    x_Z_THL'(t) = -p_mu_2*x_N_CTL(t)*x_Z_THL(t) + p_r_2*x_Z_THL(t)*(1 - x_Z_THL(t)/p_k_2),
    y1(t) = c_M_Tumor_Cells * x_M_Tumor_Cells(t),
    y2(t) = c_N_CTL * x_N_CTL(t),
    y3(t) = c_Z_THL * x_Z_THL(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000777	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000777	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
