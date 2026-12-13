ode = @ODEmodel(
    x_x'(t) = -p_a*x_v(t)*x_x(t) - p_r*(x_x(t))^(2) - p_r*x_x(t)*x_y(t) + p_r*x_x(t),
    x_y'(t) = p_a*x_v(t)*x_x(t) - p_c*x_y(t)*x_z(t) - x_y(t),
    x_v'(t) = -p_a*x_v(t)*x_x(t) + p_b*x_y(t) - p_d*x_v(t)*x_z(t) - p_e*x_v(t),
    x_z'(t) = p_m*x_y(t)*x_z(t) - p_n*x_z(t),
    y1(t) = c_x * x_x(t),
    y2(t) = c_y * x_y(t),
    y3(t) = c_v * x_v(t),
    y4(t) = c_z * x_z(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000748	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000748	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
