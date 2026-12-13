ode = @ODEmodel(
    x_x_Tumor_Cells'(t) = p_alpha*x_x_Tumor_Cells(t)*(-p_beta*x_x_Tumor_Cells(t) + 1) - x_x_Tumor_Cells(t)*x_y_Effector_Cells(t),
    x_y_Effector_Cells'(t) = -p_delta_1*x_y_Effector_Cells(t) + p_omega_1*x_x_Tumor_Cells(t)*x_y_Effector_Cells(t) + p_rho*x_y_Effector_Cells(t)*x_z_Helper_T_Cells(t),
    x_z_Helper_T_Cells'(t) = -p_delta_2*x_z_Helper_T_Cells(t) + p_omega_2*x_x_Tumor_Cells(t)*x_z_Helper_T_Cells(t) + p_sigma_2,
    y1(t) = x_x_Tumor_Cells(t),
    y2(t) = c_y_Effector_Cells * x_y_Effector_Cells(t),
    y3(t) = x_z_Helper_T_Cells(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000783	S_panel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000783	S_panel\t__seconds__\t", round(time() - t0, digits=1))
end
