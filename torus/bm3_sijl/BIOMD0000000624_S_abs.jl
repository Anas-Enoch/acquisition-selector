ode = @ODEmodel(
    x_APAP'(t) = -p_Vmax_2E1_APAP*x_APAP(t)/(p_Km_2E1_APAP + x_APAP(t)) - p_Vmax_PhaseIIEnzGlu_APAP*x_APAP(t)/(p_Km_PhaseIIEnzGlu_APAP + x_APAP(t)) - p_Vmax_PhaseIIEnzSul_APAP*x_APAP(t)/(p_Km_PhaseIIEnzSul_APAP + x_APAP(t)),
    x_NAPQI'(t) = p_Vmax_2E1_APAP*x_APAP(t)/(p_Km_2E1_APAP + x_APAP(t)) - p_kNapqiGsh*x_GSH(t)*x_NAPQI(t),
    x_GSH'(t) = p_kGsh*(p_GSHmax - x_GSH(t)) - p_kNapqiGsh*x_GSH(t)*x_NAPQI(t),
    x_NAPQIGSH'(t) = p_kNapqiGsh*x_GSH(t)*x_NAPQI(t),
    x_APAPconj_Glu'(t) = p_Vmax_PhaseIIEnzGlu_APAP*x_APAP(t)/(p_Km_PhaseIIEnzGlu_APAP + x_APAP(t)),
    x_APAPconj_Sul'(t) = p_Vmax_PhaseIIEnzSul_APAP*x_APAP(t)/(p_Km_PhaseIIEnzSul_APAP + x_APAP(t)),
    y1(t) = x_APAP(t),
    y2(t) = x_NAPQI(t),
    y3(t) = x_GSH(t),
    y4(t) = x_NAPQIGSH(t),
    y5(t) = x_APAPconj_Glu(t),
    y6(t) = x_APAPconj_Sul(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000624	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000624	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
