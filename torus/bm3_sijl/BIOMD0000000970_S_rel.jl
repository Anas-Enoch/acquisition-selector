ode = @ODEmodel(
    x_Susceptible'(t) = -(p_beta_1*p_r_1*x_Infected(t)*x_Susceptible(t) + p_beta_2*p_r_2*x_Exposed(t)*x_Susceptible(t))/p_Total_Population,
    x_Exposed'(t) = -p_alpha*x_Exposed(t) + (p_beta_1*p_r_1*x_Infected(t)*x_Susceptible(t) + p_beta_2*p_r_2*x_Exposed(t)*x_Susceptible(t))/p_Total_Population,
    x_Infected'(t) = p_alpha*x_Exposed(t) - p_gamma*x_Infected(t),
    x_Recovered'(t) = p_gamma*x_Infected(t),
    y1(t) = c_Susceptible * x_Susceptible(t),
    y2(t) = c_Exposed * x_Exposed(t),
    y3(t) = c_Infected * x_Infected(t),
    y4(t) = c_Recovered * x_Recovered(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000970	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000970	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
