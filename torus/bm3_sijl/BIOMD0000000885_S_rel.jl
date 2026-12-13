ode = @ODEmodel(
    x_B'(t) = p_a*p_u*x_B(t)*(1 - x_B(t)/p_k_1) - p_b*x_B(t)*(1 - p_u),
    x_P'(t) = p_b*x_B(t)*(1 - p_u) - p_mu_1*x_P(t),
    x_A'(t) = -p_mu_2*x_A(t) + p_r_1*x_B(t) + p_r_2*x_P(t),
    x_T'(t) = -p_beta_1*x_A(t)*x_T(t) + p_r*x_T(t)*(1 - x_T(t)/p_k_2),
    y1(t) = c_B * x_B(t),
    y2(t) = c_P * x_P(t),
    y3(t) = c_A * x_A(t),
    y4(t) = c_T * x_T(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000885	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000885	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
