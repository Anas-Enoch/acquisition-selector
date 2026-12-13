ode = @ODEmodel(
    x_S'(t) = -p_beta*x_I(t)*x_S(t) - p_r*(1 - x_V_e(t)/p_A),
    x_V'(t) = -p_ModelValue_3*x_I(t)*x_V(t)*(1 - p_ModelValue_5) + p_r*(1 - x_V_e(t)/p_A),
    x_V_e'(t) = p_r*(1 - x_V_e(t)/p_A),
    x_I'(t) = p_ModelValue_3*x_I(t)*x_V(t)*(1 - p_ModelValue_5) + p_beta*x_I(t)*x_S(t) - p_gamma*x_I(t),
    x_R'(t) = p_gamma*x_I(t),
    y1(t) = c_S * x_S(t),
    y2(t) = c_V * x_V(t),
    y3(t) = c_V_e * x_V_e(t),
    y4(t) = c_I * x_I(t),
    y5(t) = c_R * x_R(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000851	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000851	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
