ode = @ODEmodel(
    x_Py'(t) = -(p_Zn)^(2)*p_r3*x_Py(t) + p_r4*x_Py1(t),
    x_Py1'(t) = (p_Zn)^(2)*p_r3*x_Py(t) - p_k1a*x_Dw(t)*x_Py1(t) + p_k_1*x_Qw2(t) - p_r4*x_Py1(t),
    x_Dw'(t) = -p_k1a*x_Dw(t)*x_Py1(t) - p_k2*x_Dw(t)*x_Rw(t) + p_k_1*x_Qw2(t) + p_k_2*x_Qw1(t),
    x_Rw'(t) = -p_k2*x_Dw(t)*x_Rw(t) + p_k_2*x_Qw1(t),
    x_Qw1'(t) = p_k2*x_Dw(t)*x_Rw(t) - p_k_2*x_Qw1(t),
    x_Qw2'(t) = p_k1a*x_Dw(t)*x_Py1(t) - p_k_1*x_Qw2(t),
    x_Zn_2'(t) = p_r4*x_Py1(t),
    y1(t) = c_Py * x_Py(t),
    y2(t) = c_Py1 * x_Py1(t),
    y3(t) = c_Dw * x_Dw(t),
    y4(t) = c_Rw * x_Rw(t),
    y5(t) = c_Qw1 * x_Qw1(t),
    y6(t) = c_Qw2 * x_Qw2(t),
    y7(t) = c_Zn_2 * x_Zn_2(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000966	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000966	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
