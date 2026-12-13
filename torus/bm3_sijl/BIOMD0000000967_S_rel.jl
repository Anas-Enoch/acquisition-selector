ode = @ODEmodel(
    x_R'(t) = p_T/(p_k*x_V(t) + 1) - p_beta*p_p*x_R(t)*x_V(t)*(1 - p_z) - p_beta*x_R(t)*x_V(t)*(1 - p_p)*(1 - p_z) - p_u*x_R(t),
    x_L'(t) = -p_alpha*x_L(t) + p_beta*p_p*x_R(t)*x_V(t)*(1 - p_z) - p_u*x_L(t),
    x_E'(t) = p_alpha*x_L(t) + p_beta*x_R(t)*x_V(t)*(1 - p_p)*(1 - p_z) - p_delta*x_E(t),
    x_V'(t) = p_pi*x_E(t) - p_sigma*x_V(t),
    y1(t) = c_R * x_R(t),
    y2(t) = c_L * x_L(t),
    y3(t) = c_E * x_E(t),
    y4(t) = c_V * x_V(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000967	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000967	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
