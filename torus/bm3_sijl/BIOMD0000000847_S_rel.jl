ode = @ODEmodel(
    x_X_1'(t) = p_a_0 - p_a_1*x_X_1(t)/(p_K_1*(p_b*x_X_2(t) + 1) + x_X_1(t)) + p_a_2_minus*x_X_3(t)/(p_K_2_minus*(p_b2r*x_X_1(t) + 1) + x_X_3(t)) - p_a_2_plus*x_X_1(t)/(p_K_2_plus*(p_b2f*x_X_3(t) + 1) + x_X_1(t)),
    x_X_2'(t) = p_a_1*x_X_1(t)/(p_K_1*(p_b*x_X_2(t) + 1) + x_X_1(t)) - p_a_3*x_X_2(t)*x_X_3(t)/((p_K_3_2 + x_X_2(t))*(p_K_3_3 + x_X_3(t))) - p_a_5*x_X_2(t)/(p_K_5 + x_X_2(t)),
    x_X_3'(t) = -p_a_2_minus*x_X_3(t)/(p_K_2_minus*(p_b2r*x_X_1(t) + 1) + x_X_3(t)) + p_a_2_plus*x_X_1(t)/(p_K_2_plus*(p_b2f*x_X_3(t) + 1) + x_X_1(t)) - p_a_3*x_X_2(t)*x_X_3(t)/((p_K_3_2 + x_X_2(t))*(p_K_3_3 + x_X_3(t))) + p_a_4*x_X_4(t)/(p_K_4 + x_X_4(t)),
    x_X_4'(t) = p_a_3*x_X_2(t)*x_X_3(t)/((p_K_3_2 + x_X_2(t))*(p_K_3_3 + x_X_3(t))) - p_a_4*x_X_4(t)/(p_K_4 + x_X_4(t)),
    y1(t) = c_X_1 * x_X_1(t),
    y2(t) = c_X_2 * x_X_2(t),
    y3(t) = c_X_3 * x_X_3(t),
    y4(t) = c_X_4 * x_X_4(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000847	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000847	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
