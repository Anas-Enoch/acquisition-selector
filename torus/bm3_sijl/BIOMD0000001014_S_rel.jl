ode = @ODEmodel(
    x_CAR_T_cells_on_tumour'(t) = -p_alpha_1*x_CAR_T_cells_on_tumour(t)*x_Tumour_cells(t)/(p_g_C + x_CAR_T_cells_on_tumour(t)) + p_k*x_CAR_T_cells_off_tumour(t) + p_rho_C*x_CAR_T_cells_on_tumour(t)*x_Tumour_cells(t)/(p_g_T + x_Tumour_cells(t)) - x_CAR_T_cells_on_tumour(t)/p_tao_C,
    x_Tumour_cells'(t) = -p_alpha_2*x_CAR_T_cells_on_tumour(t)*x_Tumour_cells(t) + p_rho_T*x_Tumour_cells(t),
    x_CAR_T_cells_off_tumour'(t) = -p_k*x_CAR_T_cells_off_tumour(t) + p_rho_C_bar*x_B_cells(t)*x_CAR_T_cells_off_tumour(t)/(p_g_B + x_B_cells(t)) - x_CAR_T_cells_off_tumour(t)/p_tao_C,
    x_B_cells'(t) = -p_alpha_B*x_B_cells(t)*x_CAR_T_cells_off_tumour(t) - x_B_cells(t)/p_tao_B,
    y1(t) = c_CAR_T_cells_on_tumour * x_CAR_T_cells_on_tumour(t),
    y2(t) = c_Tumour_cells * x_Tumour_cells(t),
    y3(t) = c_CAR_T_cells_off_tumour * x_CAR_T_cells_off_tumour(t),
    y4(t) = c_B_cells * x_B_cells(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001014	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001014	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
