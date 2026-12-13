ode = @ODEmodel(
    x_CAR_T_cells'(t) = p_alpha*x_CAR_T_cells(t)*(x_B_cells_healthy(t) + x_Leukaemic_B_cells(t))/4 - x_CAR_T_cells(t)/p_tao_C,
    x_Leukaemic_B_cells'(t) = -p_alpha*x_CAR_T_cells(t)*x_Leukaemic_B_cells(t) + p_rho_L*x_Leukaemic_B_cells(t),
    x_B_cells_healthy'(t) = -p_alpha*x_B_cells_healthy(t)*x_CAR_T_cells(t) - x_B_cells_healthy(t)/p_tao_B,
    y1(t) = c_CAR_T_cells * x_CAR_T_cells(t),
    y2(t) = c_Leukaemic_B_cells * x_Leukaemic_B_cells(t),
    y3(t) = c_B_cells_healthy * x_B_cells_healthy(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001011	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001011	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
