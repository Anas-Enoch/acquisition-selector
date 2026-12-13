ode = @ODEmodel(
    x_Pi'(t) = -2500000000000000*p_GTP_hydrolysis_sbo_2_sbc___kb*x_Pi(t)*x_RasGDP_NF1(t)/1309 + 2500000000000000*p_GTP_hydrolysis_sbo_2_sbc___kf*x_RasGDP_minus_NF1_Pi(t)/1309,
    x_RasGTP'(t) = 2500000000000000*p_NF1_binding__kb*x_RasGTP_minus_NF1(t)/1309 - 2500000000000000*p_NF1_binding__kf*x_NF1(t)*x_RasGTP(t)/1309,
    x_RasGTP_minus_NF1'(t) = -2500000000000000*p_NF1_binding__kb*x_RasGTP_minus_NF1(t)/1309 + 2500000000000000*p_NF1_binding__kf*x_NF1(t)*x_RasGTP(t)/1309 + 2500000000000000*p_Ras_activation__kb*x_RasGTP_minus_NF1_star_(t)/1309 - 2500000000000000*p_Ras_activation__kf*x_RasGTP_minus_NF1(t)/1309,
    x_RasGTP_minus_NF1_star_'(t) = 2500000000000000*p_GTP_hydrolysis_sbo_1_sbc___kb*x_RasGDP_minus_NF1_Pi(t)/1309 - 2500000000000000*p_GTP_hydrolysis_sbo_1_sbc___kf*x_RasGTP_minus_NF1_star_(t)/1309 - 2500000000000000*p_Ras_activation__kb*x_RasGTP_minus_NF1_star_(t)/1309 + 2500000000000000*p_Ras_activation__kf*x_RasGTP_minus_NF1(t)/1309,
    x_RasGDP_minus_NF1_Pi'(t) = -2500000000000000*p_GTP_hydrolysis_sbo_1_sbc___kb*x_RasGDP_minus_NF1_Pi(t)/1309 + 2500000000000000*p_GTP_hydrolysis_sbo_1_sbc___kf*x_RasGTP_minus_NF1_star_(t)/1309 + 2500000000000000*p_GTP_hydrolysis_sbo_2_sbc___kb*x_Pi(t)*x_RasGDP_NF1(t)/1309 - 2500000000000000*p_GTP_hydrolysis_sbo_2_sbc___kf*x_RasGDP_minus_NF1_Pi(t)/1309,
    x_RasGDP_NF1'(t) = 2500000000000000*p_GAP_dissociation__kb*x_NF1(t)*x_RasGDP(t)/1309 - 2500000000000000*p_GAP_dissociation__kf*x_RasGDP_NF1(t)/1309 - 2500000000000000*p_GTP_hydrolysis_sbo_2_sbc___kb*x_Pi(t)*x_RasGDP_NF1(t)/1309 + 2500000000000000*p_GTP_hydrolysis_sbo_2_sbc___kf*x_RasGDP_minus_NF1_Pi(t)/1309,
    x_RasGDP'(t) = -2500000000000000*p_GAP_dissociation__kb*x_NF1(t)*x_RasGDP(t)/1309 + 2500000000000000*p_GAP_dissociation__kf*x_RasGDP_NF1(t)/1309,
    x_NF1'(t) = -2500000000000000*p_GAP_dissociation__kb*x_NF1(t)*x_RasGDP(t)/1309 + 2500000000000000*p_GAP_dissociation__kf*x_RasGDP_NF1(t)/1309 + 2500000000000000*p_NF1_binding__kb*x_RasGTP_minus_NF1(t)/1309 - 2500000000000000*p_NF1_binding__kf*x_NF1(t)*x_RasGTP(t)/1309,
    y1(t) = c_Pi * x_Pi(t),
    y2(t) = c_RasGTP * x_RasGTP(t),
    y3(t) = c_RasGTP_minus_NF1 * x_RasGTP_minus_NF1(t),
    y4(t) = c_RasGTP_minus_NF1_star_ * x_RasGTP_minus_NF1_star_(t),
    y5(t) = c_RasGDP_minus_NF1_Pi * x_RasGDP_minus_NF1_Pi(t),
    y6(t) = c_RasGDP_NF1 * x_RasGDP_NF1(t),
    y7(t) = c_RasGDP * x_RasGDP(t),
    y8(t) = c_NF1 * x_NF1(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000692	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000692	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
