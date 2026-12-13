ode = @ODEmodel(
    x_Susceptible'(t) = -p_beta*x_Infected(t)*x_Susceptible(t),
    x_Infected'(t) = p_beta*x_Infected(t)*x_Susceptible(t) - p_mu*x_Infected(t) - p_rho*x_Infected(t),
    x_Recovered'(t) = p_mu*x_Infected(t),
    x_Confirmed'(t) = p_rho*x_Infected(t),
    y1(t) = c_Susceptible * x_Susceptible(t),
    y2(t) = c_Infected * x_Infected(t),
    y3(t) = c_Recovered * x_Recovered(t),
    y4(t) = c_Confirmed * x_Confirmed(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000957	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000957	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
