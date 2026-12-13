ode = @ODEmodel(
    x_EpoR'(t) = p_Bmax*p_kt + p_kex*x_Epo_EpoRi(t) + p_koff*x_Epo_EpoR(t) - p_kon*x_Epo(t)*x_EpoR(t) - p_kt*x_EpoR(t),
    x_Epo'(t) = p_kex*x_Epo_EpoRi(t) + p_koff*x_Epo_EpoR(t) - p_kon*x_Epo(t)*x_EpoR(t),
    x_Epo_EpoR'(t) = -p_ke*x_Epo_EpoR(t) - p_koff*x_Epo_EpoR(t) + p_kon*x_Epo(t)*x_EpoR(t),
    x_Epo_EpoRi'(t) = -p_kde*x_Epo_EpoRi(t) - p_kdi*x_Epo_EpoRi(t) + p_ke*x_Epo_EpoR(t) - p_kex*x_Epo_EpoRi(t),
    x_dEpoi'(t) = p_kdi*x_Epo_EpoRi(t),
    x_dEpoe'(t) = p_kde*x_Epo_EpoRi(t),
    y1(t) = x_EpoR(t),
    y2(t) = x_Epo(t),
    y3(t) = x_Epo_EpoR(t),
    y4(t) = x_Epo_EpoRi(t),
    y5(t) = x_dEpoi(t),
    y6(t) = x_dEpoe(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000271	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000271	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
