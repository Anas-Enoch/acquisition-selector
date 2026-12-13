ode = @ODEmodel(
    x_Susceptible'(t) = -p_beta*p_l*x_Hospitalised(t)*x_Susceptible(t)/p_N - p_beta*x_Infectious(t)*x_Susceptible(t)/p_N - p_beta_prime*x_Super_spreaders(t)*x_Susceptible(t)/p_N,
    x_Exposed'(t) = -p_kappa*p_rho1*x_Exposed(t) - p_kappa*p_rho2*x_Exposed(t) - p_kappa*x_Exposed(t)*(-p_rho1 - p_rho2 + 1) + p_beta*p_l*x_Hospitalised(t)*x_Susceptible(t)/p_N + p_beta*x_Infectious(t)*x_Susceptible(t)/p_N + p_beta_prime*x_Super_spreaders(t)*x_Susceptible(t)/p_N,
    x_Infectious'(t) = -p_delta_i*x_Infectious(t) - p_gamma_a*x_Infectious(t) - p_gamma_i*x_Infectious(t) + p_kappa*p_rho1*x_Exposed(t),
    x_Super_spreaders'(t) = -p_delta_p*x_Super_spreaders(t) - p_gamma_a*x_Super_spreaders(t) - p_gamma_i*x_Super_spreaders(t) + p_kappa*p_rho2*x_Exposed(t),
    x_Asymptomatic'(t) = p_kappa*x_Exposed(t)*(-p_rho1 - p_rho2 + 1),
    x_Hospitalised'(t) = -p_delta_h*x_Hospitalised(t) + p_gamma_a*x_Infectious(t) + p_gamma_a*x_Super_spreaders(t) - p_gamma_r*x_Hospitalised(t),
    x_Recovered'(t) = p_gamma_i*x_Infectious(t) + p_gamma_i*x_Super_spreaders(t) + p_gamma_r*x_Hospitalised(t),
    x_Fatalities'(t) = p_delta_h*x_Hospitalised(t) + p_delta_i*x_Infectious(t) + p_delta_p*x_Super_spreaders(t),
    y1(t) = x_Susceptible(t),
    y2(t) = x_Exposed(t),
    y3(t) = x_Infectious(t),
    y4(t) = x_Super_spreaders(t),
    y5(t) = x_Asymptomatic(t),
    y6(t) = x_Hospitalised(t),
    y7(t) = x_Recovered(t),
    y8(t) = x_Fatalities(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000958	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000958	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
