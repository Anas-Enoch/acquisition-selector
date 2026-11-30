ode = @ODEmodel(
    x_z'(t) = -p_v1__k1*x_z(t) - p_v2__k21*x_e(t)*x_z(t) + p_v2__k22*x_ez(t),
    x_e'(t) = p_v1__k1*x_z(t) - p_v2__k21*x_e(t)*x_z(t) + p_v2__k22*x_ez(t) + 2*p_v3__k3*x_ez(t),
    x_w'(t) = p_v1__k1*x_z(t) + p_v3__k3*x_ez(t),
    x_ez'(t) = p_v2__k21*x_e(t)*x_z(t) - p_v2__k22*x_ez(t) - p_v3__k3*x_ez(t),
    y1(t) = c_z * x_z(t),
    y2(t) = c_e * x_e(t),
    y3(t) = c_w * x_w(t),
    y4(t) = c_ez * x_ez(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000092	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000092	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
