ode = @ODEmodel(
    x_x1'(t) = -p_p1*x_x1(t) - p_p12*(x_x1(t) - 2*x_x5(t)/3) - p_p3*x_x1(t) + p_p4*x_x3(t) - p_p6*x_x1(t)*(p_p8 - x_x2(t)) + p_p7*x_x2(t),
    x_x2'(t) = p_p6*x_x1(t)*(p_p8 - x_x2(t)) - p_p7*x_x2(t),
    x_x3'(t) = p_p1*x_x1(t) + p_p10*x_x4(t) - p_p2*x_x3(t) + p_p3*x_x1(t) - p_p4*x_x3(t) - p_p5*x_x3(t) - p_p9*x_x3(t)*(p_p11 - x_x4(t)),
    x_x4'(t) = -p_p10*x_x4(t) + p_p9*x_x3(t)*(p_p11 - x_x4(t)),
    x_x5'(t) = p_p12*(x_x1(t) - 2*x_x5(t)/3) + p_p2*x_x3(t) + p_p5*x_x3(t),
    y1(t) = c_x1 * x_x1(t),
    y2(t) = c_x2 * x_x2(t),
    y3(t) = c_x3 * x_x3(t),
    y4(t) = c_x4 * x_x4(t),
    y5(t) = c_x5 * x_x5(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000197	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000197	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
