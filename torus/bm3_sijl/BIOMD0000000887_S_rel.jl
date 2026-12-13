ode = @ODEmodel(
    x_x'(t) = -p_beta*x_x(t)*x_y(t) + p_lambda - p_mu_1*x_x(t),
    x_u'(t) = p_beta*x_x(t)*x_y(t) - p_mu_2*x_u(t) + p_r*x_y(t) - p_tau*x_u(t),
    x_y'(t) = -p_gamma*x_y(t)*x_z(t) - p_mu_3*x_y(t) + p_tau*x_u(t),
    x_z'(t) = -p_mu_4*x_z(t) + p_nu*x_y(t),
    y1(t) = c_x * x_x(t),
    y2(t) = c_u * x_u(t),
    y3(t) = c_y * x_y(t),
    y4(t) = c_z * x_z(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000887	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000887	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
