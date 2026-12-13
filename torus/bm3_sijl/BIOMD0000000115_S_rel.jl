ode = @ODEmodel(
    x_x'(t) = -p_alpha*(x_y(t))^(4)*(x_x(t) - x_y(t))/((p_a)^(4) + (x_y(t))^(4)) - p_k*(x_x(t) - x_y(t)) + p_k1*x_y(t),
    x_y'(t) = p_alpha*(x_y(t))^(4)*(x_x(t) - x_y(t))/((p_a)^(4) + (x_y(t))^(4)) - p_beta*x_y(t) + p_gamma + p_k*(x_x(t) - x_y(t)) - p_k1*x_y(t),
    y1(t) = c_x * x_x(t),
    y2(t) = c_y * x_y(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000115	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000115	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
