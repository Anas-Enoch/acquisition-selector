ode = @ODEmodel(
    x_X'(t) = 2*p_S*p_r1__k1*x_Y(t) - p_r2__k2*(x_X(t))^(2) - p_r3__k3*x_X(t)*x_Y(t) - p_r4__k4*x_X(t),
    x_Y'(t) = -p_S*p_r1__k1*x_Y(t) + p_r2__k2*(x_X(t))^(2),
    y1(t) = c_X * x_X(t),
    y2(t) = c_Y * x_Y(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000233	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000233	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
