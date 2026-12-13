ode = @ODEmodel(
    x_Susceptible'(t) = -p_beta*x_Infected(t)*x_Susceptible(t)/x_Total_population(t),
    x_Exposed'(t) = p_beta*x_Infected(t)*x_Susceptible(t)/x_Total_population(t) - p_epsilon*x_Exposed(t),
    x_Infected'(t) = -p_alpha*x_Infected(t) + p_epsilon*x_Exposed(t) - p_gamma*x_Infected(t),
    x_Recovered'(t) = p_gamma*x_Infected(t),
    x_Deceased'(t) = p_alpha*x_Infected(t),
    x_Total_population'(t) = 0,
    y1(t) = c_Susceptible * x_Susceptible(t),
    y2(t) = c_Exposed * x_Exposed(t),
    y3(t) = c_Infected * x_Infected(t),
    y4(t) = c_Recovered * x_Recovered(t),
    y5(t) = c_Deceased * x_Deceased(t),
    y6(t) = c_Total_population * x_Total_population(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000974	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000974	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
