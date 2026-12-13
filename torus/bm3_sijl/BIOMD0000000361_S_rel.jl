ode = @ODEmodel(
    x_VIIa_TF'(t) = -p_reaction_1__k1*x_VIIa_TF(t)*x_X(t) + p_reaction_1__k2*x_VIIa_TF_X(t) + p_reaction_3__k1*x_VIIa_TF_Xa(t) - p_reaction_3__k2*x_VIIa_TF(t)*x_Xa(t) - p_reaction_5__k1*x_VIIa_TF(t)*x_Xa_TFPI(t) + p_reaction_5__k2*x_Xa_TFPI_VIIa_TF(t),
    x_X'(t) = -p_reaction_1__k1*x_VIIa_TF(t)*x_X(t) + p_reaction_1__k2*x_VIIa_TF_X(t),
    x_VIIa_TF_X'(t) = p_reaction_1__k1*x_VIIa_TF(t)*x_X(t) - p_reaction_1__k2*x_VIIa_TF_X(t) - p_reaction_2__k1*x_VIIa_TF_X(t),
    x_VIIa_TF_Xa'(t) = p_reaction_2__k1*x_VIIa_TF_X(t) - p_reaction_3__k1*x_VIIa_TF_Xa(t) + p_reaction_3__k2*x_VIIa_TF(t)*x_Xa(t),
    x_Xa'(t) = p_reaction_3__k1*x_VIIa_TF_Xa(t) - p_reaction_3__k2*x_VIIa_TF(t)*x_Xa(t) - p_reaction_4__k1*x_TFPI(t)*x_Xa(t) + p_reaction_4__k2*x_Xa_TFPI(t),
    x_TFPI'(t) = -p_reaction_4__k1*x_TFPI(t)*x_Xa(t) + p_reaction_4__k2*x_Xa_TFPI(t),
    x_Xa_TFPI'(t) = p_reaction_4__k1*x_TFPI(t)*x_Xa(t) - p_reaction_4__k2*x_Xa_TFPI(t) - p_reaction_5__k1*x_VIIa_TF(t)*x_Xa_TFPI(t) + p_reaction_5__k2*x_Xa_TFPI_VIIa_TF(t),
    x_Xa_TFPI_VIIa_TF'(t) = p_reaction_5__k1*x_VIIa_TF(t)*x_Xa_TFPI(t) - p_reaction_5__k2*x_Xa_TFPI_VIIa_TF(t),
    y1(t) = c_VIIa_TF * x_VIIa_TF(t),
    y2(t) = c_X * x_X(t),
    y3(t) = c_VIIa_TF_X * x_VIIa_TF_X(t),
    y4(t) = c_VIIa_TF_Xa * x_VIIa_TF_Xa(t),
    y5(t) = c_Xa * x_Xa(t),
    y6(t) = c_TFPI * x_TFPI(t),
    y7(t) = c_Xa_TFPI * x_Xa_TFPI(t),
    y8(t) = c_Xa_TFPI_VIIa_TF * x_Xa_TFPI_VIIa_TF(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000361	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000361	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
