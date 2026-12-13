ode = @ODEmodel(
    x_Abeta'(t) = p_Source*p_kprod + 2*p_kdedimer*x_AbDim(t) - p_kdeg*x_Abeta(t)*x_Nep(t)/1000 - p_kdimer*x_Abeta(t)*(x_Abeta(t) - 1) + p_kdisagg*x_AbP(t) - p_kpg*(x_AbP(t))^(2)*x_Abeta(t)/((p_kpghalf)^(2) + (x_AbP(t))^(2)),
    x_AbDim'(t) = -p_kdedimer*x_AbDim(t) + p_kdimer*x_Abeta(t)*(x_Abeta(t) - 1)/2 - p_kpf*x_AbDim(t)*(x_AbDim(t) - 1),
    x_AbP'(t) = -p_kdisagg*x_AbP(t) + 2*p_kpf*x_AbDim(t)*(x_AbDim(t) - 1) + p_kpg*(x_AbP(t))^(2)*x_Abeta(t)/((p_kpghalf)^(2) + (x_AbP(t))^(2)),
    x_Nep'(t) = -p_kdegNep*x_Nep(t),
    y1(t) = c_Abeta * x_Abeta(t),
    y2(t) = c_AbDim * x_AbDim(t),
    y3(t) = c_AbP * x_AbP(t),
    y4(t) = c_Nep * x_Nep(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000462	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000462	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
