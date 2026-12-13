ode = @ODEmodel(
    x_S'(t) = p_g_0*x_D(t)/(p_h3*x_S(t) + 1) + p_r_0*x_S(t)*(2*p_p_0/(p_h2*x_D(t) + 1) - 1)/(p_h1*x_D(t) + 1),
    x_D'(t) = -p_a*x_D(t) - p_g_0*x_D(t)/(p_h3*x_S(t) + 1) + 2*p_r_0*x_S(t)*(-p_p_0/(p_h2*x_D(t) + 1) + 1)/(p_h1*x_D(t) + 1),
    y1(t) = c_S * x_S(t),
    y2(t) = c_D * x_D(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000774	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000774	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
