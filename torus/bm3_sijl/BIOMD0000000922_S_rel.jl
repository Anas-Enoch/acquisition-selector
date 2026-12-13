ode = @ODEmodel(
    x_Population_of_Eggs'(t) = p_Ar*p_ep - x_Population_of_Eggs(t)*(p_Me + p_Te),
    x_Population_of_Larvae'(t) = -p_K0*(x_Population_of_Larvae(t))^(2) + p_Te*x_Population_of_Eggs(t) - x_Population_of_Larvae(t)*(p_Ml + p_Tl),
    x_Population_of_Pupae'(t) = p_Tl*x_Population_of_Larvae(t) - x_Population_of_Pupae(t)*(p_Mp + p_Tp),
    y1(t) = c_Population_of_Eggs * x_Population_of_Eggs(t),
    y2(t) = c_Population_of_Larvae * x_Population_of_Larvae(t),
    y3(t) = c_Population_of_Pupae * x_Population_of_Pupae(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000922	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000922	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
