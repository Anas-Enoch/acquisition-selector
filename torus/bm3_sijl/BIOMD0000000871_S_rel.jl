ode = @ODEmodel(
    x_p100'(t) = p_canon*p_p100_mRNA_Expressions__k/(p_canon + p_p100_mRNA_Expressions__Kd) - p_p100_NIK_binding__k1*x_NIK(t)*x_p100(t) + p_p100_NIK_binding__k2*x_p100_NIK(t) - p_p100_degradation__k1*x_p100(t) - 2*p_p100_dimerization__k1*(x_p100(t))^(2) + 2*p_p100_dimerization__k2*x_IkBd(t),
    x_p52'(t) = -p_RelB_p52_Binding__k1*x_RelB(t)*x_p52(t) + p_RelB_p52_Binding__k2*x_RelB_p52(t) + p_p100_processing__k1*x_p100_NIK(t) - p_p52_degradation__k1*x_p52(t),
    x_NIK'(t) = -p_IkBd_NIK_binding__k1*x_IkBd(t)*x_NIK(t) + p_IkBd_NIK_binding__k2*x_IkBd_NIK(t) + p_IkBd_degradation_by_NIK__k1*x_IkBd_NIK(t) - p_p100_NIK_binding__k1*x_NIK(t)*x_p100(t) + p_p100_NIK_binding__k2*x_p100_NIK(t) + p_p100_processing__k1*x_p100_NIK(t),
    x_IkBd'(t) = -p_IkBd_NIK_binding__k1*x_IkBd(t)*x_NIK(t) + p_IkBd_NIK_binding__k2*x_IkBd_NIK(t) - p_IkBd_degradation__k1*x_IkBd(t) + p_p100_dimerization__k1*(x_p100(t))^(2) - p_p100_dimerization__k2*x_IkBd(t),
    x_IkBd_NIK'(t) = p_IkBd_NIK_binding__k1*x_IkBd(t)*x_NIK(t) - p_IkBd_NIK_binding__k2*x_IkBd_NIK(t) - p_IkBd_degradation_by_NIK__k1*x_IkBd_NIK(t),
    x_p100_NIK'(t) = p_p100_NIK_binding__k1*x_NIK(t)*x_p100(t) - p_p100_NIK_binding__k2*x_p100_NIK(t) - p_p100_processing__k1*x_p100_NIK(t),
    x_RelB'(t) = p_RelB_Expression__k*p_canon/(p_RelB_Expression__Kd + p_canon) - p_RelB_degradation__k1*x_RelB(t) - p_RelB_p52_Binding__k1*x_RelB(t)*x_p52(t) + p_RelB_p52_Binding__k2*x_RelB_p52(t),
    x_RelB_p52'(t) = p_RelB_p52_Binding__k1*x_RelB(t)*x_p52(t) - p_RelB_p52_Binding__k2*x_RelB_p52(t) - p_RelB_p52_degradation__k1*x_RelB_p52(t),
    y1(t) = c_p100 * x_p100(t),
    y2(t) = c_p52 * x_p52(t),
    y3(t) = c_NIK * x_NIK(t),
    y4(t) = c_IkBd * x_IkBd(t),
    y5(t) = c_IkBd_NIK * x_IkBd_NIK(t),
    y6(t) = c_p100_NIK * x_p100_NIK(t),
    y7(t) = c_RelB * x_RelB(t),
    y8(t) = c_RelB_p52 * x_RelB_p52(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000871	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000871	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
