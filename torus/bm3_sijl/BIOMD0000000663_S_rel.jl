ode = @ODEmodel(
    x_x'(t) = -p_Beta*x_v(t)*x_x(t) - p_d*x_x(t) + p_r*x_v(t)*x_x(t) - p_r*x_v(t)*x_x(t)*(x_x(t) + x_y(t))/p_k,
    x_y'(t) = p_Beta*x_v(t)*x_x(t) - p_a*x_y(t) + p_r*x_v(t)*x_y(t) - p_r*x_v(t)*x_y(t)*(x_x(t) + x_y(t))/p_k,
    x_v'(t) = p_eta*x_y(t) - p_u*x_v(t),
    y1(t) = c_x * x_x(t),
    y2(t) = c_y * x_y(t),
    y3(t) = c_v * x_v(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000663	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000663	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
