ode = @ODEmodel(
    x_RuBP'(t) = p_ATP*p_Ru5P_K__Vm*x_Ru5P(t)/((p_ATP + p_Ru5P_K__K2)*(p_Ru5P_K__K1 + x_Ru5P(t))) - p_RuBisCO__V*x_RuBP(t)/(p_RuBisCO__Km + x_RuBP(t)),
    x_PGA'(t) = -p_ATP*p_PGA_K__Vm*x_PGA(t)/((p_ATP + p_PGA_K__K2)*(p_PGA_K__K1 + x_PGA(t))) - p_PGA2sink__V*x_PGA(t)/(p_PGA2sink__Km + x_PGA(t)) + 2*p_RuBisCO__V*x_RuBP(t)/(p_RuBisCO__Km + x_RuBP(t)),
    x_DPGA'(t) = p_ATP*p_PGA_K__Vm*x_PGA(t)/((p_ATP + p_PGA_K__K2)*(p_PGA_K__K1 + x_PGA(t))) - p_GAP_DH__V*x_DPGA(t)/(p_GAP_DH__Km + x_DPGA(t)),
    x_GAP'(t) = -p_GAP2Ru5P__V*x_GAP(t)/(p_GAP2Ru5P__Km + x_GAP(t)) - p_GAP2sink__V*x_GAP(t)/(p_GAP2sink__Km + x_GAP(t)) + p_GAP_DH__V*x_DPGA(t)/(p_GAP_DH__Km + x_DPGA(t)),
    x_Ru5P'(t) = -p_ATP*p_Ru5P_K__Vm*x_Ru5P(t)/((p_ATP + p_Ru5P_K__K2)*(p_Ru5P_K__K1 + x_Ru5P(t))) + 3*p_GAP2Ru5P__V*x_GAP(t)/(5*(p_GAP2Ru5P__Km + x_GAP(t))),
    y1(t) = c_RuBP * x_RuBP(t),
    y2(t) = c_PGA * x_PGA(t),
    y3(t) = c_DPGA * x_DPGA(t),
    y4(t) = c_GAP * x_GAP(t),
    y5(t) = c_Ru5P * x_Ru5P(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000388	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000388	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
