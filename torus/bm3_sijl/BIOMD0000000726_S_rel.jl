ode = @ODEmodel(
    x_S_d'(t) = p_A - p_beta*x_I_d(t)*x_S_d(t) - p_k*x_S_d(t) + p_lambda*x_R_d(t) - p_m*x_S_d(t) + p_sigma*x_E_d(t)*(1 - p_gamma),
    x_E_d'(t) = p_beta*x_I_d(t)*x_S_d(t) - p_gamma*p_sigma*x_E_d(t) - p_k*x_E_d(t) - p_m*x_E_d(t) - p_sigma*x_E_d(t)*(1 - p_gamma),
    x_I_d'(t) = p_gamma*p_sigma*x_E_d(t) - p_m*x_I_d(t) - p_mu*x_I_d(t),
    x_R_d'(t) = p_k*x_E_d(t) + p_k*x_S_d(t) - p_lambda*x_R_d(t) - p_m*x_R_d(t),
    x_S_h'(t) = p_B - p_beta_dh*x_I_d(t)*x_S_h(t) + p_lambda_h*x_R_h(t) - p_m_h*x_S_h(t) + p_sigma_h*x_E_h(t)*(1 - p_gamma_h),
    x_E_h'(t) = p_beta_dh*x_I_d(t)*x_S_h(t) - p_gamma_h*p_sigma_h*x_E_h(t) - p_k_h*x_E_h(t) - p_m_h*x_E_h(t) - p_sigma_h*x_E_h(t)*(1 - p_gamma_h),
    x_I_h'(t) = p_gamma_h*p_sigma_h*x_E_h(t) - p_m_h*x_I_h(t) - p_mu_h*x_I_h(t),
    x_R_h'(t) = p_k_h*x_E_h(t) - p_lambda_h*x_R_h(t) - p_m_h*x_R_h(t),
    y1(t) = c_S_d * x_S_d(t),
    y2(t) = c_E_d * x_E_d(t),
    y3(t) = c_I_d * x_I_d(t),
    y4(t) = c_R_d * x_R_d(t),
    y5(t) = c_S_h * x_S_h(t),
    y6(t) = c_E_h * x_E_h(t),
    y7(t) = c_I_h * x_I_h(t),
    y8(t) = c_R_h * x_R_h(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000726	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000726	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
