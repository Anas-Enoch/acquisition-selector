ode = @ODEmodel(
    x_L'(t) = p_alpha*p_p*x_U(t)*x_V(t) - p_delta*x_L(t) + p_r*x_L(t) - x_L(t)*(-p_alpha*x_U(t)*x_V(t)*(1 - p_p) + p_g*x_U(t) + x_L(t)*(-p_delta + p_r))/(x_L(t) + x_U(t)),
    x_U'(t) = -p_alpha*x_U(t)*x_V(t) + p_g*x_U(t) - x_U(t)*(-p_alpha*x_U(t)*x_V(t)*(1 - p_p) + p_g*x_U(t) + x_L(t)*(-p_delta + p_r))/(x_L(t) + x_U(t)),
    x_V'(t) = p_alpha*p_b*x_U(t)*x_V(t)*(1 - p_p) - p_alpha*x_L(t)*x_V(t) + p_b*p_delta*x_L(t) - p_gamma*x_V(t),
    y1(t) = c_L * x_L(t),
    y2(t) = c_U * x_U(t),
    y3(t) = c_V * x_V(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000884	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000884	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
