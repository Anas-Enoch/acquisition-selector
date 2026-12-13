ode = @ODEmodel(
    x_H2_HMPt'(t) = -p_ATP*p_FolK__k1*x_H2_HMPt(t) + p_H2_HMPt_production__v + p_PanB__k1*x_CH2_THF(t),
    x_H2_HMPterinPP'(t) = p_ATP*p_FolK__k1*x_H2_HMPt(t) - p_FolP__k1*x_H2_HMPterinPP(t)*x_p_ABA(t),
    x_p_ABA'(t) = -p_FolP__k1*x_H2_HMPterinPP(t)*x_p_ABA(t) + p_PanB__k1*x_CH2_THF(t) + p_p_ABA_production__v,
    x_H2_Pteroate'(t) = -p_ATP*p_FolC__k1*p_L_Glutamate*x_H2_Pteroate(t) + p_FolP__k1*x_H2_HMPterinPP(t)*x_p_ABA(t),
    x_DHF'(t) = p_ATP*p_FolC__k1*p_L_Glutamate*x_H2_Pteroate(t) - p_FolA__k1*p_NADPH*x_DHF(t),
    x_THF'(t) = p_FolA__k1*p_NADPH*x_DHF(t) - p_GlyA__k1*p_L_serine*x_THF(t) + p_GlyA__k2*p_Glycine*x_CH2_THF(t) - p_THF_drain__V*x_THF(t)/(p_THF_drain__Km + x_THF(t)),
    x_CH2_THF'(t) = -p_CH2_THF_drain__V*x_CH2_THF(t)/(p_CH2_THF_drain__Km + x_CH2_THF(t)) + p_GlyA__k1*p_L_serine*x_THF(t) - p_GlyA__k2*p_Glycine*x_CH2_THF(t) - p_PanB__k1*x_CH2_THF(t),
    y1(t) = c_H2_HMPt * x_H2_HMPt(t),
    y2(t) = c_H2_HMPterinPP * x_H2_HMPterinPP(t),
    y3(t) = c_p_ABA * x_p_ABA(t),
    y4(t) = c_H2_Pteroate * x_H2_Pteroate(t),
    y5(t) = c_DHF * x_DHF(t),
    y6(t) = c_THF * x_THF(t),
    y7(t) = c_CH2_THF * x_CH2_THF(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000639	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000639	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
