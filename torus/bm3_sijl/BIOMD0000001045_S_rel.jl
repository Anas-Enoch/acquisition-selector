ode = @ODEmodel(
    x_Infected'(t) = p_beta*x_Infected(t)*x_Susceptible(t) - p_k*x_Infected(t),
    x_Recovered'(t) = p_k*x_Infected(t),
    x_Susceptible'(t) = -p_beta*x_Infected(t)*x_Susceptible(t),
    y1(t) = c_Infected * x_Infected(t),
    y2(t) = c_Recovered * x_Recovered(t),
    y3(t) = c_Susceptible * x_Susceptible(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001045	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001045	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
