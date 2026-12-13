ode = @ODEmodel(
    x_T'(t) = -p_delta1*x_T(t) - p_k*x_T(t)*x_V_I(t) + p_lambda,
    x_T_i'(t) = -p_delta*x_T_i(t) + p_k*x_T(t)*x_V_I(t),
    x_V_I'(t) = p_N*p_delta*x_T_i(t)*(1 - p_np) - p_c*x_V_I(t),
    x_V_NI'(t) = p_N*p_delta*p_np*x_T_i(t) - p_c*x_V_NI(t),
    y1(t) = c_T * x_T(t),
    y2(t) = c_T_i * x_T_i(t),
    y3(t) = c_V_I * x_V_I(t),
    y4(t) = c_V_NI * x_V_NI(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000875	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000875	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
