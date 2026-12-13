ode = @ODEmodel(
    x_T'(t) = p_g*x_T(t)*(p_rho*x_H(t) + 1) - p_ut*x_I(t)*x_T(t),
    x_I'(t) = -p_an*x_I(t)*x_N(t) + p_an*x_N(t) - p_av*x_I(t)*x_V(t) + p_av*x_V(t) - p_ui*x_I(t)*x_T(t),
    x_V'(t) = -p_ai*x_I(t)*x_V(t) + p_ai*x_I(t) - p_at*x_T(t)*x_V(t) + p_at*x_T(t) - p_uv*x_T(t)*x_V(t),
    x_N'(t) = p_beta*x_N(t)*x_V(t) - p_beta*x_N(t) - p_beta*x_V(t) + p_beta - p_un*x_I(t)*x_N(t),
    x_H'(t) = -p_delta*p_gamma*(x_H(t))^(2) + p_delta*p_gamma*x_H(t) + p_gamma*(x_H(t))^(2)*x_V(t) - p_gamma*x_H(t)*x_V(t),
    y1(t) = c_T * x_T(t),
    y2(t) = c_I * x_I(t),
    y3(t) = c_V * x_V(t),
    y4(t) = c_N * x_N(t),
    y5(t) = c_H * x_H(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000745	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000745	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
