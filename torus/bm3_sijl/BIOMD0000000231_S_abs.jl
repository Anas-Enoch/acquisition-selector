ode = @ODEmodel(
    x_ATP'(t) = -p_Vm2*x_AMP(t)*x_ATP(t)/(p_K + p_Km2AMP*x_ATP(t) + p_Km2ATP*x_AMP(t) + x_AMP(t)*x_ATP(t)) - p_Vmapp1*x_ATP(t)/(p_Kmapp1 + x_ATP(t)) + p_Vmapp3*x_ADP(t)/(p_Kmapp3 + x_ADP(t)),
    x_AMP'(t) = -p_Vm2*x_AMP(t)*x_ATP(t)/(p_K + p_Km2AMP*x_ATP(t) + p_Km2ATP*x_AMP(t) + x_AMP(t)*x_ATP(t)) + p_Vmapp1*x_ATP(t)/(p_Kmapp1 + x_ATP(t)),
    x_ADP'(t) = 2*p_Vm2*x_AMP(t)*x_ATP(t)/(p_K + p_Km2AMP*x_ATP(t) + p_Km2ATP*x_AMP(t) + x_AMP(t)*x_ATP(t)) - p_Vmapp3*x_ADP(t)/(p_Kmapp3 + x_ADP(t)),
    x_Pyr'(t) = p_Vmapp3*x_ADP(t)/(p_Kmapp3 + x_ADP(t)) - p_k4*x_Pyr(t),
    x_NADH'(t) = -p_k4*x_Pyr(t),
    y1(t) = x_ATP(t),
    y2(t) = x_AMP(t),
    y3(t) = x_ADP(t),
    y4(t) = x_Pyr(t),
    y5(t) = x_NADH(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000231	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000231	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
