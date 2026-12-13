ode = @ODEmodel(
    x_x0'(t) = -p_ax*x_x0(t) - p_dx0*x_x0(t) - p_rm*x_s(t)*x_x0(t) + p_rx*x_s(t)*x_x0(t)/((p_ModelValue_5*x_x0(t) + p_ModelValue_6*x_y0(t))^(2) + 1),
    x_x1'(t) = p_Ax*p_ax*x_x0(t) - p_dx1*x_x1(t),
    x_y0'(t) = -p_ModelValue_1*x_y0(t) - p_ModelValue_3*x_y0(t) + p_rm*x_s(t)*x_x0(t) + p_ry*x_s(t)*x_y0(t)/((p_ModelValue_15*x_x0(t) + p_ModelValue_16*x_y0(t))^(2) + 1),
    x_y1'(t) = p_ModelValue_1*p_ModelValue_2*x_y0(t) - p_ModelValue_4*x_y1(t),
    x_a'(t) = p_ModelValue_3*x_y0(t) + p_ModelValue_4*x_y1(t) + p_dx0*x_x0(t) + p_dx1*x_x1(t) - p_ea*x_a(t)*x_s(t),
    x_s'(t) = -p_es*x_s(t) + p_inflammation + p_rs*x_a(t),
    y1(t) = c_x0 * x_x0(t),
    y2(t) = c_x1 * x_x1(t),
    y3(t) = c_y0 * x_y0(t),
    y4(t) = c_y1 * x_y1(t),
    y5(t) = c_a * x_a(t),
    y6(t) = c_s * x_s(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000852	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000852	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
