ode = @ODEmodel(
    x_T_Tumor_Cells'(t) = p_a_1*x_T_Tumor_Cells(t)*(-p_b_1__1*x_T_Tumor_Cells(t) + 1) - p_alpha_1*x_L_CD8_T_Cells(t)*x_T_Tumor_Cells(t) - p_u_1*x_T_Tumor_Cells(t),
    x_L_CD8_T_Cells'(t) = -p_alpha_2*x_L_CD8_T_Cells(t)*x_T_Tumor_Cells(t) + p_beta_1*x_L_CD8_T_Cells(t)*(x_D_Dendritic_Cells(t) + x_H_CD4_T_Cells(t)) - p_e*x_L_CD8_T_Cells(t),
    x_D_Dendritic_Cells'(t) = p_a_2*x_D_Dendritic_Cells(t)*(-p_b_2__1*x_D_Dendritic_Cells(t) + 1) - p_beta_2*x_D_Dendritic_Cells(t)*x_L_CD8_T_Cells(t) + p_u_2,
    x_H_CD4_T_Cells'(t) = p_a_3*x_H_CD4_T_Cells(t)*(-p_b_3__1*x_H_CD4_T_Cells(t) + 1) - p_beta_3*x_H_CD4_T_Cells(t)*x_L_CD8_T_Cells(t),
    y1(t) = c_T_Tumor_Cells * x_T_Tumor_Cells(t),
    y2(t) = c_L_CD8_T_Cells * x_L_CD8_T_Cells(t),
    y3(t) = c_D_Dendritic_Cells * x_D_Dendritic_Cells(t),
    y4(t) = c_H_CD4_T_Cells * x_H_CD4_T_Cells(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000880	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000880	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
