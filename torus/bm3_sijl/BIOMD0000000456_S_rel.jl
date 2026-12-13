ode = @ODEmodel(
    x_x1'(t) = p_v1__e1*(p_v1__p1*p_y1*x_x2(t) - x_x1(t)*x_x3(t))/(p_y1*x_x2(t) + p_y1 + x_x1(t)*x_x3(t) + x_x1(t) + x_x2(t) + x_x3(t) + 1) - p_v3__e3*(p_v3__p3*x_x1(t) - p_y2)/(p_y2 + x_x1(t) + 1) - p_v4__e4*(p_v4__p4*x_x1(t) - p_y3)/(p_y3 + x_x1(t) + 1),
    x_x2'(t) = -p_v1__e1*(p_v1__p1*p_y1*x_x2(t) - x_x1(t)*x_x3(t))/(p_y1*x_x2(t) + p_y1 + x_x1(t)*x_x3(t) + x_x1(t) + x_x2(t) + x_x3(t) + 1) + p_v2__e2*(p_v2__p2*p_y4*x_x3(t) - p_y5*x_x2(t))/(p_y4*x_x3(t) + p_y4 + p_y5*x_x2(t) + p_y5 + x_x2(t) + x_x3(t) + 1),
    x_x3'(t) = p_v1__e1*(p_v1__p1*p_y1*x_x2(t) - x_x1(t)*x_x3(t))/(p_y1*x_x2(t) + p_y1 + x_x1(t)*x_x3(t) + x_x1(t) + x_x2(t) + x_x3(t) + 1) - p_v2__e2*(p_v2__p2*p_y4*x_x3(t) - p_y5*x_x2(t))/(p_y4*x_x3(t) + p_y4 + p_y5*x_x2(t) + p_y5 + x_x2(t) + x_x3(t) + 1),
    x_x4'(t) = p_v6__e6*p_v6__p6*p_y7 - p_v7__e7*p_v7__p7,
    y1(t) = c_x1 * x_x1(t),
    y2(t) = c_x2 * x_x2(t),
    y3(t) = c_x3 * x_x3(t),
    y4(t) = c_x4 * x_x4(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000456	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000456	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
