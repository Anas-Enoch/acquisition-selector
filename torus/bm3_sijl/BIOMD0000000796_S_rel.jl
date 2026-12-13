ode = @ODEmodel(
    x_C'(t) = p_a1*x_C(t)*(1 - x_C(t)/p_k1) - p_b1*x_C(t)*x_T(t) - p_u1*x_C(t),
    x_E'(t) = p_a2*x_E(t)*(1 - x_E(t)/p_k2) - p_u2*x_E(t) - p_y*x_E(t)*x_T(t),
    x_T'(t) = p_a3*x_A(t)*x_T(t)*(1 - x_T(t)/p_k3) - p_b2*x_C(t)*x_T(t) - p_u3*x_T(t),
    x_P'(t) = -p_d*x_P(t) - p_u4*x_P(t) + p_y*x_E(t)*x_T(t),
    x_A'(t) = p_d*x_P(t) + p_e*x_A(t)*x_T(t)*(1 - x_A(t)/p_k4) - p_u5*x_A(t),
    y1(t) = c_C * x_C(t),
    y2(t) = c_E * x_E(t),
    y3(t) = c_T * x_T(t),
    y4(t) = c_P * x_P(t),
    y5(t) = c_A * x_A(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000796	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000796	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
