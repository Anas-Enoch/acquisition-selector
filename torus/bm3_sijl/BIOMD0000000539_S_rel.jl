ode = @ODEmodel(
    x_A'(t) = -p_alpha*x_A(t)*x_gB(t) - p_deltaA*x_A(t) - p_gamma*x_A(t)*x_B(t) + p_rhoA + p_theta*x_AgB(t),
    x_AgB'(t) = p_alpha*x_A(t)*x_gB(t) - p_theta*x_AgB(t),
    x_gB'(t) = -p_alpha*x_A(t)*x_gB(t) + p_theta*x_AgB(t),
    x_rB'(t) = -p_deltar*x_rB(t) + p_rhob*x_AgB(t) + p_rhof*x_gB(t),
    x_B'(t) = p_beta*x_rB(t) - p_deltaB*x_B(t) - p_gamma*x_A(t)*x_B(t),
    x_AB'(t) = -p_deltaAB*x_AB(t) + p_gamma*x_A(t)*x_B(t),
    y1(t) = c_A * x_A(t),
    y2(t) = c_AgB * x_AgB(t),
    y3(t) = c_gB * x_gB(t),
    y4(t) = c_rB * x_rB(t),
    y5(t) = c_B * x_B(t),
    y6(t) = c_AB * x_AB(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000539	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000539	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
