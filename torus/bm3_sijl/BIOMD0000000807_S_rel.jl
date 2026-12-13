ode = @ODEmodel(
    x_normalized_normal_cell_n'(t) = -p_K*p_beta_1*x_normalized_cancer_cell_a(t)*x_normalized_normal_cell_n(t) - p_beta_4*x_normalized_normal_cell_n(t)*x_normalized_pre_cancer_cell_g(t) - p_mu_N*x_normalized_normal_cell_n(t) + p_r_N/p_K,
    x_normalized_pre_cancer_cell_g'(t) = -p_K*p_beta_2*x_normalized_normal_cell_n(t)*x_normalized_pre_cancer_cell_g(t) - p_beta_5*x_normalized_cancer_cell_a(t)*x_normalized_pre_cancer_cell_g(t) - p_delta*(x_normalized_pre_cancer_cell_g(t))^(2)/(x_normalized_pre_cancer_cell_g(t) + p_xi/p_K) - p_mu_G*x_normalized_pre_cancer_cell_g(t) + p_r_G*x_normalized_pre_cancer_cell_g(t) - p_xi_G*x_normalized_pre_cancer_cell_g(t),
    x_normalized_cancer_cell_a'(t) = -p_K*p_beta_3*x_normalized_cancer_cell_a(t)*x_normalized_normal_cell_n(t) - p_beta_6*x_normalized_cancer_cell_a(t)*x_normalized_pre_cancer_cell_g(t) + p_delta*(x_normalized_pre_cancer_cell_g(t))^(2)/(x_normalized_pre_cancer_cell_g(t) + p_xi/p_K) - p_mu_A*x_normalized_cancer_cell_a(t) + p_r_A*x_normalized_cancer_cell_a(t)*(-p_K*x_normalized_cancer_cell_a(t)/p_K_A + 1) - p_xi_A*x_normalized_cancer_cell_a(t),
    y1(t) = c_normalized_normal_cell_n * x_normalized_normal_cell_n(t),
    y2(t) = c_normalized_pre_cancer_cell_g * x_normalized_pre_cancer_cell_g(t),
    y3(t) = c_normalized_cancer_cell_a * x_normalized_cancer_cell_a(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000807	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000807	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
