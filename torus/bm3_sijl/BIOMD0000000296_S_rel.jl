ode = @ODEmodel(
    x_C1'(t) = p_kc1*x_C1(t)*(1 - (x_C1(t) + x_C2(t))/p_Cm) - x_C1(t)*(p_D + p_K1*((p_IPTG)^(2)/((p_IPTG)^(2) + 25) + (1//2))/(p_K1 + (x_A2(t))^(2))),
    x_C2'(t) = p_kc2*x_C2(t)*(1 - (x_C1(t) + x_C2(t))/p_Cm) - x_C2(t)*(p_D + p_d2*(x_A1(t))^(2)/(p_K2 + (x_A1(t))^(2))),
    x_A1'(t) = p_kA1*x_C1(t) - x_A1(t)*(p_D + p_dAA1),
    x_A2'(t) = -x_A2(t)*(p_D + p_dAA2) + x_C2(t)*(3*(p_IPTG)^(2)/(100*((p_IPTG)^(2) + 25)) + (1//50)),
    y1(t) = c_C1 * x_C1(t),
    y2(t) = c_C2 * x_C2(t),
    y3(t) = c_A1 * x_A1(t),
    y4(t) = c_A2 * x_A2(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000296	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000296	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
