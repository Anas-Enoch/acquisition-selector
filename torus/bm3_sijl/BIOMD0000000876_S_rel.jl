ode = @ODEmodel(
    x_C_Uninfected_CD4'(t) = p_C_ast*p_lambda - p_beta*x_C_Uninfected_CD4(t)*x_V_Virus(t) - p_lambda*x_C_Uninfected_CD4(t),
    x_I_Infected_CD4'(t) = -p_a*x_I_Infected_CD4(t) + p_beta*x_C_Uninfected_CD4(t)*x_V_Virus(t) - p_rho*x_F_CTL(t)*x_I_Infected_CD4(t),
    x_F_CTL'(t) = -p_b*x_F_CTL(t) + p_e*x_C_Uninfected_CD4(t)*x_F_CTL(t)*x_V_Virus(t)/(p_C_ast + x_F_CTL(t)),
    x_V_Virus'(t) = p_N*p_a*x_I_Infected_CD4(t) - p_k*x_V_Virus(t),
    y1(t) = c_C_Uninfected_CD4 * x_C_Uninfected_CD4(t),
    y2(t) = c_I_Infected_CD4 * x_I_Infected_CD4(t),
    y3(t) = c_F_CTL * x_F_CTL(t),
    y4(t) = c_V_Virus * x_V_Virus(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000876	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000876	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
