ode = @ODEmodel(
    x_L'(t) = -p_reaction_0__k1*x_L(t)*x_R(t) + p_reaction_0__k2*x_RL(t),
    x_R'(t) = -p_reaction_0__k1*x_L(t)*x_R(t) + p_reaction_0__k2*x_RL(t) + p_reaction_1__v - p_reaction_2__k1*x_R(t),
    x_G'(t) = p_reaction_3__k1*x_Gbg(t)*x_Gd(t) - p_reaction_4__k1*x_G(t)*x_RL(t),
    x_Gbg'(t) = -p_reaction_3__k1*x_Gbg(t)*x_Gd(t) + p_reaction_4__k1*x_G(t)*x_RL(t),
    x_Gd'(t) = -p_reaction_3__k1*x_Gbg(t)*x_Gd(t) + p_reaction_6__k1*x_Ga(t),
    x_Ga'(t) = p_reaction_4__k1*x_G(t)*x_RL(t) - p_reaction_6__k1*x_Ga(t),
    x_RL'(t) = p_reaction_0__k1*x_L(t)*x_R(t) - p_reaction_0__k2*x_RL(t) - p_reaction_5__k1*x_RL(t),
    y1(t) = c_L * x_L(t),
    y2(t) = c_R * x_R(t),
    y3(t) = c_G * x_G(t),
    y4(t) = c_Gbg * x_Gbg(t),
    y5(t) = c_Gd * x_Gd(t),
    y6(t) = c_Ga * x_Ga(t),
    y7(t) = c_RL * x_RL(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000072	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000072	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
