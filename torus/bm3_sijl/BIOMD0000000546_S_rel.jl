ode = @ODEmodel(
    x_s1'(t) = -p_beta_a*x_s1(t)*x_s3(t) + p_rho_E*x_s1(t),
    x_s2'(t) = p_beta_a*x_s1(t)*x_s3(t) - p_delta_Es*x_s2(t),
    x_s3'(t) = -p_c_V*x_s3(t) + p_pi_a*x_s2(t),
    y1(t) = c_s1 * x_s1(t),
    y2(t) = c_s2 * x_s2(t),
    y3(t) = c_s3 * x_s3(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000546	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000546	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
