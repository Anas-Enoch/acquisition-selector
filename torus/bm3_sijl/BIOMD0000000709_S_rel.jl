ode = @ODEmodel(
    x_S_a'(t) = -p_beta_a*x_I_a(t)*x_S_a(t) + p_r_a*x_S_a(t)*(-1 + x_S_a(t)/p_m_a)*(1 - x_S_a(t)/p_M_a),
    x_I_a'(t) = p_beta_a*x_I_a(t)*x_S_a(t) - p_delta_a*x_I_a(t) - p_mu_a*x_I_a(t),
    x_S_h'(t) = -p_beta_h*x_I_a(t)*x_S_h(t) - p_mu_h*x_S_h(t) + p_pi_h,
    x_I_h'(t) = p_beta_h*x_I_a(t)*x_S_h(t) - p_delta_h*x_I_h(t) - p_gamma*x_I_h(t) - p_mu_h*x_I_h(t),
    x_R_h'(t) = p_gamma*x_I_h(t) - p_mu_h*x_R_h(t),
    y1(t) = c_S_a * x_S_a(t),
    y2(t) = c_I_a * x_I_a(t),
    y3(t) = c_S_h * x_S_h(t),
    y4(t) = c_I_h * x_I_h(t),
    y5(t) = c_R_h * x_R_h(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000709	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000709	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
