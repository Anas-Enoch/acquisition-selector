ode = @ODEmodel(
    x_C1'(t) = -p_alpha1*x_C1(t) + p_rho1*x_C1(t)/(p_ModelValue_39*(x_C1(t) + x_C2(t) + x_C3(t)) + 1),
    x_C2'(t) = p_alpha1*x_C1(t) - p_alpha2*x_C2(t) + p_rho2*x_C2(t)/(p_ModelValue_39*(x_C1(t) + x_C2(t) + x_C3(t)) + 1),
    x_C3'(t) = p_alpha2*x_C2(t) - p_alpha3*x_C3(t),
    y1(t) = c_C1 * x_C1(t),
    y2(t) = c_C2 * x_C2(t),
    y3(t) = c_C3 * x_C3(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001056	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001056	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
