ode = @ODEmodel(
    x_P'(t) = p_reaction_0__a*x_Q(t) - p_reaction_1__V*x_P(t)/(p_reaction_1__Km + x_P(t)),
    x_Q'(t) = p_reaction_2__V1*(1 - x_Q(t))/(p_reaction_2__K1 - x_Q(t) + 1) - p_reaction_3__V2*x_Q(t)*x_R(t)/(p_reaction_3__K2 + x_Q(t)),
    x_R'(t) = p_reaction_4__V3*x_P(t)*(1 - x_R(t))/(p_reaction_4__k3 - x_R(t) + 1) - p_reaction_5__V*x_R(t)/(p_reaction_5__Km + x_R(t)),
    y1(t) = c_P * x_P(t),
    y2(t) = c_Q * x_Q(t),
    y3(t) = c_R * x_R(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000079	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000079	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
