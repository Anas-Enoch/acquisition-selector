ode = @ODEmodel(
    x_e'(t) = p_a*p_k4*x_p(t) - p_k1*x_e(t)*x_x(t) + p_k2*x_p(t) + p_k4_prime*x_p(t)*x_x(t),
    x_x'(t) = -p_k1*x_e(t)*x_x(t) + p_k2*x_p(t) - p_k4_prime*x_p(t)*x_x(t),
    x_p'(t) = -p_a*p_k4*x_p(t) + p_k1*x_e(t)*x_x(t) - p_k2*x_p(t) - p_k4_prime*x_p(t)*x_x(t),
    x_p1'(t) = p_k4_prime*x_p(t)*x_x(t),
    x_p2'(t) = p_a*p_k4*x_p(t),
    y1(t) = c_e * x_e(t),
    y2(t) = c_x * x_x(t),
    y3(t) = c_p * x_p(t),
    y4(t) = c_p1 * x_p1(t),
    y5(t) = c_p2 * x_p2(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000282	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000282	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
