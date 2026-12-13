ode = @ODEmodel(
    x_s1'(t) = -p_k_endo__k1*x_s1(t) + p_k_exo__k2*x_s2(t) + p_k_golgi__k3*p_s6 - p_k_shed__k4*x_s1(t),
    x_s2'(t) = p_k_endo__k1*x_s1(t) - p_k_exo__k2*x_s2(t) - p_k_le__k6*x_s2(t),
    x_s3'(t) = p_k_le__k6*x_s2(t) - p_k_lys__k7*x_s3(t),
    x_s4'(t) = -p_k_deg__k8*x_s4(t) + p_k_lys__k7*x_s3(t),
    x_release'(t) = p_k_deg__k8*x_s4(t),
    x_shedding'(t) = p_k_shed__k4*x_s1(t),
    y1(t) = c_s1 * x_s1(t),
    y2(t) = c_s2 * x_s2(t),
    y3(t) = c_s3 * x_s3(t),
    y4(t) = c_s4 * x_s4(t),
    y5(t) = c_release * x_release(t),
    y6(t) = c_shedding * x_shedding(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000830	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000830	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
