ode = @ODEmodel(
    x_I'(t) = -p_delta*x_I(t) - p_mu*x_I(t)*x_N(t) - p_mu1*x_I(t)*x_T(t) + p_rho*x_I(t)*x_N(t)/(p_m + x_N(t)) + p_rho1*x_I(t)*x_T(t)/(p_m1 + x_T(t)) + p_sigma,
    x_N'(t) = -p_beta1*p_r*(x_N(t))^(2) - p_gamma*x_N(t)*x_T(t) - p_r*x_I(t)*x_N(t) + p_r*x_N(t),
    x_T'(t) = -p_alpha1*p_alpha2*(x_T(t))^(2) + p_alpha1*x_T(t) - p_alpha3*x_I(t)*x_T(t) + p_beta2*x_N(t)*x_T(t),
    y1(t) = c_I * x_I(t),
    y2(t) = c_N * x_N(t),
    y3(t) = c_T * x_T(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001052	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001052	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
