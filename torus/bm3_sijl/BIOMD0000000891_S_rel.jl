ode = @ODEmodel(
    x_u'(t) = p_r_1*x_u(t)*(1 - x_u(t)) - x_u(t)*(p_alpha_1*x_v(t) + p_alpha_2*x_w(t))/(p_k_1 + x_u(t)),
    x_v'(t) = -p_alpha_3*x_u(t)*x_v(t)/(p_k_2 + x_u(t)) + p_r_2*x_v(t)*(1 - x_v(t)),
    x_w'(t) = -p_alpha_4*x_u(t)*x_w(t)/(p_k_4 + x_u(t)) + p_gamma_1*x_u(t)*x_w(t)/(p_k_3 + x_u(t)) - p_mu_1*x_w(t),
    y1(t) = c_u * x_u(t),
    y2(t) = c_v * x_v(t),
    y3(t) = c_w * x_w(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000891	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000891	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
