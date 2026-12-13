ode = @ODEmodel(
    x_m'(t) = -p_delta_m*x_m(t) + p_mu_m/((p_kappa_m)^(3)*(1 + (x_c(t))^(4)/(p_kappa_c)^(4))^(3) + 1),
    x_h'(t) = -p_delta_h*x_h(t) + x_m(t),
    x_c'(t) = -p_delta_c*x_c(t) + p_mu_c*x_h(t),
    y1(t) = c_m * x_m(t),
    y2(t) = c_h * x_h(t),
    y3(t) = c_c * x_c(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000890	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000890	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
