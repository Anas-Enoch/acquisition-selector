ode = @ODEmodel(
    x_x'(t) = p_a*x_x(t)*(p_epsilon + x_x(t) + x_y(t))/((p_b*(x_x(t) + x_y(t) + x_z(t)) + 1)*(p_epsilon + p_g*x_z(t) + x_x(t) + x_y(t))) - p_c*x_x(t),
    x_y'(t) = p_A*x_y(t)*(p_epsilon + x_x(t) + x_y(t))/((p_B*(x_x(t) + x_y(t) + x_z(t)) + 1)*(p_G*x_z(t) + p_epsilon + x_x(t) + x_y(t))) - p_C*x_y(t),
    x_z'(t) = p_a*x_z(t)*(-p_h*(x_x(t) + x_y(t))/(p_epsilon + p_h*(x_x(t) + x_y(t)) + x_z(t)) + 1)/(p_b*(x_x(t) + x_y(t) + x_z(t)) + 1) - p_c*x_z(t),
    y1(t) = c_x * x_x(t),
    y2(t) = c_y * x_y(t),
    y3(t) = c_z * x_z(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000800	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000800	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
