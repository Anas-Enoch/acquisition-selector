ode = @ODEmodel(
    x_A'(t) = -p_a1*x_A(t)*x_S(t)*(1 - x_R(t)) + p_a2*x_R(t)*x_S(t),
    x_R'(t) = p_a1*x_A(t)*(1 - x_R(t)) - p_a2*x_R(t),
    x_S'(t) = -p_fk*x_C(t)*x_R(t)/(p_rk + x_R(t)),
    x_C'(t) = -p_fk*x_C(t)*x_R(t)/(p_rk + x_R(t)) + p_v1*(p_u - x_C(t))*(-x_C(t) + x_S(t)) - p_v2*x_C(t),
    y1(t) = c_A * x_A(t),
    y2(t) = c_R * x_R(t),
    y3(t) = c_S * x_S(t),
    y4(t) = c_C * x_C(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000802	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000802	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
