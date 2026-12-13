ode = @ODEmodel(
    x_x'(t) = -p_alpha_k*x_x(t)*x_y(t)/(p_k + x_x(t)) - p_alpha_x*x_x(t) + p_beta_x*p_psi,
    x_y'(t) = p_alpha_0*x_y0(t) - p_alpha_y*x_y(t),
    x_y0'(t) = -p_alpha_0*x_y0(t) + p_beta_y*p_psi*x_x(t),
    y1(t) = c_x * x_x(t),
    y2(t) = c_y * x_y(t),
    y3(t) = c_y0 * x_y0(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000157	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000157	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
