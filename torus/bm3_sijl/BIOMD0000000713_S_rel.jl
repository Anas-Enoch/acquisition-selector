ode = @ODEmodel(
    x_T'(t) = -p_beta*x_T(t)*x_V(t) + p_r_T_Tmax*x_T(t)/(x_I(t) + x_T(t)) - p_r_T_d*x_T(t) + p_s*x_I(t),
    x_I'(t) = -p_D*p_r_T_d*x_I(t) + p_beta*x_T(t)*x_V(t) + p_r_T_Tmax*x_I(t)/((p_R + 1)*(x_I(t) + x_T(t))) - p_r_T_d*x_I(t)/(p_R + 1),
    x_V'(t) = -p_beta*x_T(t)*x_V(t) - p_c*x_V(t) + p_pstar*x_I(t),
    y1(t) = c_T * x_T(t),
    y2(t) = c_I * x_I(t),
    y3(t) = c_V * x_V(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000713	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000713	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
