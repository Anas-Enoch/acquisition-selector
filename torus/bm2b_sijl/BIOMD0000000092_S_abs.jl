ode = @ODEmodel(
    x_z'(t) = -p_v1__k1*x_z(t) - p_v2__k21*x_e(t)*x_z(t) + p_v2__k22*x_ez(t),
    x_e'(t) = p_v1__k1*x_z(t) - p_v2__k21*x_e(t)*x_z(t) + p_v2__k22*x_ez(t) + 2*p_v3__k3*x_ez(t),
    x_w'(t) = p_v1__k1*x_z(t) + p_v3__k3*x_ez(t),
    x_ez'(t) = p_v2__k21*x_e(t)*x_z(t) - p_v2__k22*x_ez(t) - p_v3__k3*x_ez(t),
    y1(t) = x_z(t),
    y2(t) = x_e(t),
    y3(t) = x_w(t),
    y4(t) = x_ez(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000092	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000092	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
