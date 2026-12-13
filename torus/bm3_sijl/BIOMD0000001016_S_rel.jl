ode = @ODEmodel(
    x_C3'(t) = -p_d1*x_C3(t) - p_k1*x_C3(t) - p_k2*x_C3(t)*x_C3bBb(t)/(p_k3 + x_C3(t)) + p_ks1,
    x_C3b'(t) = p_k1*x_C3(t) + p_k2*x_C3(t)*x_C3bBb(t)/(p_k3 + x_C3(t)) - p_k4*x_C3b(t)*x_Factor_B(t) + p_k5*x_C3bB_closed(t) + p_k6*x_C3bBb(t),
    x_C3bB_closed'(t) = p_k10*x_C3bB_open(t) + p_k4*x_C3b(t)*x_Factor_B(t) - p_k5*x_C3bB_closed(t) - p_k9*x_C3bB_closed(t),
    x_C3bB_open'(t) = -p_k10*x_C3bB_open(t) - p_k7*x_C3bB_open(t)*x_Factor_D(t)/(p_k8 + x_C3bB_open(t)) + p_k9*x_C3bB_closed(t),
    x_C3bBb'(t) = -p_k6*x_C3bBb(t) + p_k7*x_C3bB_open(t)*x_Factor_D(t)/(p_k8 + x_C3bB_open(t)),
    x_Bb'(t) = p_k6*x_C3bBb(t),
    x_Factor_B'(t) = -p_d2*x_Factor_B(t) - p_k4*x_C3b(t)*x_Factor_B(t) + p_k5*x_C3bB_closed(t) + p_ks2,
    x_Factor_D'(t) = 0,
    y1(t) = c_C3 * x_C3(t),
    y2(t) = c_C3b * x_C3b(t),
    y3(t) = c_C3bB_closed * x_C3bB_closed(t),
    y4(t) = c_C3bB_open * x_C3bB_open(t),
    y5(t) = c_C3bBb * x_C3bBb(t),
    y6(t) = c_Bb * x_Bb(t),
    y7(t) = c_Factor_B * x_Factor_B(t),
    y8(t) = c_Factor_D * x_Factor_D(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001016	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001016	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
