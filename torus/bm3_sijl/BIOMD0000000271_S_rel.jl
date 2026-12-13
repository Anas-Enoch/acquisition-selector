ode = @ODEmodel(
    x_EpoR'(t) = p_Bmax*p_kt + p_kex*x_Epo_EpoRi(t) + p_koff*x_Epo_EpoR(t) - p_kon*x_Epo(t)*x_EpoR(t) - p_kt*x_EpoR(t),
    x_Epo'(t) = p_kex*x_Epo_EpoRi(t) + p_koff*x_Epo_EpoR(t) - p_kon*x_Epo(t)*x_EpoR(t),
    x_Epo_EpoR'(t) = -p_ke*x_Epo_EpoR(t) - p_koff*x_Epo_EpoR(t) + p_kon*x_Epo(t)*x_EpoR(t),
    x_Epo_EpoRi'(t) = -p_kde*x_Epo_EpoRi(t) - p_kdi*x_Epo_EpoRi(t) + p_ke*x_Epo_EpoR(t) - p_kex*x_Epo_EpoRi(t),
    x_dEpoi'(t) = p_kdi*x_Epo_EpoRi(t),
    x_dEpoe'(t) = p_kde*x_Epo_EpoRi(t),
    y1(t) = c_EpoR * x_EpoR(t),
    y2(t) = c_Epo * x_Epo(t),
    y3(t) = c_Epo_EpoR * x_Epo_EpoR(t),
    y4(t) = c_Epo_EpoRi * x_Epo_EpoRi(t),
    y5(t) = c_dEpoi * x_dEpoi(t),
    y6(t) = c_dEpoe * x_dEpoe(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000271	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000271	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
