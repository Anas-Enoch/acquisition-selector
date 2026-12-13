ode = @ODEmodel(
    x_X_Complex'(t) = p_k_1*x_C_Cancer_Uncomplexed(t)*(p_ModelValue_11 - x_X_Complex(t)) - p_k_2*x_X_Complex(t) - p_k_3*x_X_Complex(t),
    x_P_Perforin'(t) = -p_k_4*x_C_Cancer_Uncomplexed(t)*x_P_Perforin(t) + p_k_p*(p_ModelValue_11 - x_X_Complex(t))/(p_k_m_2*x_C_Cancer_Uncomplexed(t)*(p_ModelValue_11 + p_k_m_1 - x_X_Complex(t))),
    x_C_Cancer_Uncomplexed'(t) = p_k*x_C_Cancer_Uncomplexed(t) - p_k_1*x_C_Cancer_Uncomplexed(t)*(p_ModelValue_11 - x_X_Complex(t)) + p_k_2*x_X_Complex(t) - p_k_4*x_C_Cancer_Uncomplexed(t)*x_P_Perforin(t) - p_k_5*(x_C_Cancer_Uncomplexed(t))^(2),
    x_T_ast'(t) = p_k*x_T_ast(t) - p_k_5*(x_T_ast(t))^(2),
    y1(t) = c_X_Complex * x_X_Complex(t),
    y2(t) = c_P_Perforin * x_P_Perforin(t),
    y3(t) = c_C_Cancer_Uncomplexed * x_C_Cancer_Uncomplexed(t),
    y4(t) = c_T_ast * x_T_ast(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000812	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000812	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
