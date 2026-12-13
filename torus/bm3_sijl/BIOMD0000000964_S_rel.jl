ode = @ODEmodel(
    x_Susceptible'(t) = p_b - p_beta_1*x_Pathogen_0(t)*x_Susceptible(t)/(p_alpha_1*x_Pathogen_0(t) + 1) - p_beta_2*x_Susceptible(t)*(x_Infected_Asymptomatic(t) + x_Infected_Symptomatic(t))/(p_alpha_2*(x_Infected_Asymptomatic(t) + x_Infected_Symptomatic(t)) + 1) - p_mu*x_Susceptible(t) + p_psi*x_Exposed(t),
    x_Exposed'(t) = p_beta_1*x_Pathogen_0(t)*x_Susceptible(t)/(p_alpha_1*x_Pathogen_0(t) + 1) + p_beta_2*x_Susceptible(t)*(x_Infected_Asymptomatic(t) + x_Infected_Symptomatic(t))/(p_alpha_2*(x_Infected_Asymptomatic(t) + x_Infected_Symptomatic(t)) + 1) - p_delta*p_omega*x_Exposed(t) - p_mu*x_Exposed(t) - p_omega*x_Exposed(t)*(1 - p_delta) - p_psi*x_Exposed(t),
    x_Infected_Symptomatic'(t) = p_delta*p_omega*x_Exposed(t) - p_gamma_S*x_Infected_Symptomatic(t) - x_Infected_Symptomatic(t)*(p_mu + p_sigma),
    x_Infected_Asymptomatic'(t) = -p_gamma_A*x_Infected_Asymptomatic(t) + p_omega*x_Exposed(t)*(1 - p_delta) - x_Infected_Asymptomatic(t)*(p_mu + p_sigma),
    x_Recovered'(t) = p_gamma_A*x_Infected_Asymptomatic(t) + p_gamma_S*x_Infected_Symptomatic(t) - p_mu*x_Recovered(t),
    x_Pathogen_0'(t) = p_eta_A*x_Infected_Asymptomatic(t) + p_eta_S*x_Infected_Symptomatic(t) - p_mu_p*x_Pathogen_0(t),
    y1(t) = c_Susceptible * x_Susceptible(t),
    y2(t) = c_Exposed * x_Exposed(t),
    y3(t) = c_Infected_Symptomatic * x_Infected_Symptomatic(t),
    y4(t) = c_Infected_Asymptomatic * x_Infected_Asymptomatic(t),
    y5(t) = c_Recovered * x_Recovered(t),
    y6(t) = c_Pathogen_0 * x_Pathogen_0(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000964	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000964	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
