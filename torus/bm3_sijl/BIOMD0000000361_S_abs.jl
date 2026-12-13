ode = @ODEmodel(
    x_VIIa_TF'(t) = -p_reaction_1__k1*x_VIIa_TF(t)*x_X(t) + p_reaction_1__k2*x_VIIa_TF_X(t) + p_reaction_3__k1*x_VIIa_TF_Xa(t) - p_reaction_3__k2*x_VIIa_TF(t)*x_Xa(t) - p_reaction_5__k1*x_VIIa_TF(t)*x_Xa_TFPI(t) + p_reaction_5__k2*x_Xa_TFPI_VIIa_TF(t),
    x_X'(t) = -p_reaction_1__k1*x_VIIa_TF(t)*x_X(t) + p_reaction_1__k2*x_VIIa_TF_X(t),
    x_VIIa_TF_X'(t) = p_reaction_1__k1*x_VIIa_TF(t)*x_X(t) - p_reaction_1__k2*x_VIIa_TF_X(t) - p_reaction_2__k1*x_VIIa_TF_X(t),
    x_VIIa_TF_Xa'(t) = p_reaction_2__k1*x_VIIa_TF_X(t) - p_reaction_3__k1*x_VIIa_TF_Xa(t) + p_reaction_3__k2*x_VIIa_TF(t)*x_Xa(t),
    x_Xa'(t) = p_reaction_3__k1*x_VIIa_TF_Xa(t) - p_reaction_3__k2*x_VIIa_TF(t)*x_Xa(t) - p_reaction_4__k1*x_TFPI(t)*x_Xa(t) + p_reaction_4__k2*x_Xa_TFPI(t),
    x_TFPI'(t) = -p_reaction_4__k1*x_TFPI(t)*x_Xa(t) + p_reaction_4__k2*x_Xa_TFPI(t),
    x_Xa_TFPI'(t) = p_reaction_4__k1*x_TFPI(t)*x_Xa(t) - p_reaction_4__k2*x_Xa_TFPI(t) - p_reaction_5__k1*x_VIIa_TF(t)*x_Xa_TFPI(t) + p_reaction_5__k2*x_Xa_TFPI_VIIa_TF(t),
    x_Xa_TFPI_VIIa_TF'(t) = p_reaction_5__k1*x_VIIa_TF(t)*x_Xa_TFPI(t) - p_reaction_5__k2*x_Xa_TFPI_VIIa_TF(t),
    y1(t) = x_VIIa_TF(t),
    y2(t) = x_X(t),
    y3(t) = x_VIIa_TF_X(t),
    y4(t) = x_VIIa_TF_Xa(t),
    y5(t) = x_Xa(t),
    y6(t) = x_TFPI(t),
    y7(t) = x_Xa_TFPI(t),
    y8(t) = x_Xa_TFPI_VIIa_TF(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000361	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000361	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
