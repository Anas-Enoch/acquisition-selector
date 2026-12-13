ode = @ODEmodel(
    x_EpoR'(t) = p_Bmax_SAv*p_kt + p_koff_SAv*x_SAv_EpoR(t) - p_kon_SAv*x_EpoR(t)*x_SAv(t) - p_kt*x_EpoR(t),
    x_SAv'(t) = p_kex_SAv*x_SAv_EpoRi(t) + p_koff_SAv*x_SAv_EpoR(t) - p_kon_SAv*x_EpoR(t)*x_SAv(t),
    x_SAv_EpoR'(t) = -p_koff_SAv*x_SAv_EpoR(t) + p_kon_SAv*x_EpoR(t)*x_SAv(t) - p_kt*x_SAv_EpoR(t),
    x_SAv_EpoRi'(t) = -p_kde*x_SAv_EpoRi(t) - p_kdi*x_SAv_EpoRi(t) - p_kex_SAv*x_SAv_EpoRi(t) + p_kt*x_SAv_EpoR(t),
    x_dSAvi'(t) = p_kdi*x_SAv_EpoRi(t),
    x_dSAve'(t) = p_kde*x_SAv_EpoRi(t),
    y1(t) = c_EpoR * x_EpoR(t),
    y2(t) = c_SAv * x_SAv(t),
    y3(t) = c_SAv_EpoR * x_SAv_EpoR(t),
    y4(t) = c_SAv_EpoRi * x_SAv_EpoRi(t),
    y5(t) = c_dSAvi * x_dSAvi(t),
    y6(t) = c_dSAve * x_dSAve(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000272	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000272	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
