ode = @ODEmodel(
    x_U'(t) = -p_du*x_E(t)*x_U(t)/(p_he + x_E(t)) - p_dv*x_U(t)*x_V(t)/(p_hu + x_U(t)) + p_r*x_U(t)*(1 - (x_I(t) + x_U(t))/p_K),
    x_I'(t) = -p_delta*x_I(t) - p_du*x_E(t)*x_I(t)/(p_he + x_E(t)) + p_dv*x_U(t)*x_V(t)/(p_hu + x_U(t)),
    x_M'(t) = p_pm*x_M(t)*x_V(t)*(1 - x_M(t)/p_m)/(p_hv + x_V(t)),
    x_E'(t) = -p_de*x_E(t) - p_dt*x_E(t)*x_U(t) + p_pe*x_M(t)*(x_U(t) + x_V(t))/(p_hv + x_U(t) + x_V(t)),
    x_V'(t) = p_b*p_delta*x_I(t) - p_w*x_V(t),
    y1(t) = c_U * x_U(t),
    y2(t) = c_I * x_I(t),
    y3(t) = c_M * x_M(t),
    y4(t) = c_E * x_E(t),
    y5(t) = c_V * x_V(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000766	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000766	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
