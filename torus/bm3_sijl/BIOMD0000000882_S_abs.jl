ode = @ODEmodel(
    x_Susceptible'(t) = -p_beta*x_Susceptible(t)*x_Zombie(t) - p_delta*x_Susceptible(t) + p_p,
    x_Zombie'(t) = -p_alpha*x_Susceptible(t)*x_Zombie(t) + p_beta*x_Susceptible(t)*x_Zombie(t) + p_zeta*x_Removal(t),
    x_Removal'(t) = p_alpha*x_Susceptible(t)*x_Zombie(t) + p_delta*x_Susceptible(t) - p_zeta*x_Removal(t),
    y1(t) = x_Susceptible(t),
    y2(t) = x_Zombie(t),
    y3(t) = x_Removal(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000882	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000882	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
