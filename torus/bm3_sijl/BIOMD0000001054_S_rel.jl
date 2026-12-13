ode = @ODEmodel(
    x_Fbna'(t) = p_k*x_C0(t) - p_k1*x_Fbna(t)*x_Thb(t) + p_k1_0*x_C1(t) - p_k3*x_C1(t)*x_Fbna(t) + p_k3_0*x_C2(t),
    x_FM'(t) = p_k2*x_C1(t) - p_k2_0*x_FM(t)*x_Thb(t) + p_k4*x_C2(t) - p_k4_0*x_C1(t)*x_FM(t),
    x_Thb'(t) = p_k*x_C0(t) - p_k1*x_Fbna(t)*x_Thb(t) + p_k1_0*x_C1(t) + p_k2*x_C1(t) - p_k2_0*x_FM(t)*x_Thb(t) - p_k_0*x_Fbni(t)*x_Thb(t) + p_k_1*x_C0(t),
    x_Fbni'(t) = -p_k_0*x_Fbni(t)*x_Thb(t) + p_k_1*x_C0(t),
    x_C0'(t) = -p_k*x_C0(t) + p_k_0*x_Fbni(t)*x_Thb(t) - p_k_1*x_C0(t),
    x_C1'(t) = p_k1*x_Fbna(t)*x_Thb(t) - p_k1_0*x_C1(t) - p_k2*x_C1(t) + p_k2_0*x_FM(t)*x_Thb(t) - p_k3*x_C1(t)*x_Fbna(t) + p_k3_0*x_C2(t) + p_k4*x_C2(t) - p_k4_0*x_C1(t)*x_FM(t),
    x_C2'(t) = p_k3*x_C1(t)*x_Fbna(t) - p_k3_0*x_C2(t) - p_k4*x_C2(t) + p_k4_0*x_C1(t)*x_FM(t),
    y1(t) = c_Fbna * x_Fbna(t),
    y2(t) = c_FM * x_FM(t),
    y3(t) = c_Thb * x_Thb(t),
    y4(t) = c_Fbni * x_Fbni(t),
    y5(t) = c_C0 * x_C0(t),
    y6(t) = c_C1 * x_C1(t),
    y7(t) = c_C2 * x_C2(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001054	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001054	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
