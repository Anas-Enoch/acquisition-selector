ode = @ODEmodel(
    x_M'(t) = -p_alpha_1*x_M(t) - p_alpha_2*x_M(t) + p_lambda/(p_rho*x_A(t) + 1),
    x_C1'(t) = p_alpha_1*x_M(t) - p_beta*x_C1(t) - p_delta*x_C1(t),
    x_C2'(t) = -p_beta*x_C2(t) + p_delta*x_C1(t) - p_delta*x_C2(t),
    x_A'(t) = p_delta*x_C2(t) - p_epsilon*x_A(t) + p_gamma_1*x_T(t) + p_gamma_3*x_A(t)*x_T(t),
    x_T'(t) = p_epsilon*x_A(t) - p_gamma_1*x_T(t) - p_gamma_2*x_T(t) - p_gamma_3*x_A(t)*x_T(t),
    y1(t) = c_M * x_M(t),
    y2(t) = c_C1 * x_C1(t),
    y3(t) = c_C2 * x_C2(t),
    y4(t) = c_A * x_A(t),
    y5(t) = c_T * x_T(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000840	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000840	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
