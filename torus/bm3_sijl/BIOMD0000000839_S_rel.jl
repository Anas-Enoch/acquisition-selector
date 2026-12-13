ode = @ODEmodel(
    x_BMAL1'(t) = p_ModelValue_0*(p_ModelValue_2)^(2)*x_ROR(t)/((p_ModelValue_1 + x_ROR(t))*((p_ModelValue_2)^(2) + (x_REV(t))^(2))) - p_gamma_bp*x_BMAL1(t)*x_PERCRY(t),
    x_ROR'(t) = p_ModelValue_0*(p_ModelValue_2)^(2)*x_ROR(t)/((p_ModelValue_1 + x_ROR(t))*((p_ModelValue_2)^(2) + (x_REV(t))^(2))) + p_ModelValue_3*x_BMAL1(t)/(p_ModelValue_4 + p_ModelValue_5*x_BMAL1(t)*x_CRY(t) + x_BMAL1(t)) - p_gamma_ror*x_ROR(t),
    x_REV'(t) = 2*p_ModelValue_3*x_BMAL1(t)/(p_ModelValue_4 + p_ModelValue_5*x_BMAL1(t)*x_CRY(t) + x_BMAL1(t)) + p_ModelValue_6*p_ModelValue_8*x_DBP(t)/((p_ModelValue_8 + x_E4BP4(t))*(p_k_D + x_DBP(t))) - p_gamma_rev*x_REV(t),
    x_DBP'(t) = p_ModelValue_3*x_BMAL1(t)/(p_ModelValue_4 + p_ModelValue_5*x_BMAL1(t)*x_CRY(t) + x_BMAL1(t)) - p_gamma_db*x_DBP(t),
    x_E4BP4'(t) = 2*p_ModelValue_0*(p_ModelValue_2)^(2)*x_ROR(t)/((p_ModelValue_1 + x_ROR(t))*((p_ModelValue_2)^(2) + (x_REV(t))^(2))) - p_gamma_E4*x_E4BP4(t),
    x_CRY'(t) = 2*p_ModelValue_0*(p_ModelValue_2)^(2)*x_ROR(t)/((p_ModelValue_1 + x_ROR(t))*((p_ModelValue_2)^(2) + (x_REV(t))^(2))) + p_ModelValue_3*x_BMAL1(t)/(p_ModelValue_4 + p_ModelValue_5*x_BMAL1(t)*x_CRY(t) + x_BMAL1(t)) - p_gamma_c*x_CRY(t) + p_gamma_cp*x_PERCRY(t) - p_gamma_pc*x_CRY(t)*x_PER(t),
    x_PER'(t) = p_ModelValue_3*x_BMAL1(t)/(p_ModelValue_4 + p_ModelValue_5*x_BMAL1(t)*x_CRY(t) + x_BMAL1(t)) + p_ModelValue_6*p_ModelValue_8*x_DBP(t)/((p_ModelValue_8 + x_E4BP4(t))*(p_k_D + x_DBP(t))) + p_gamma_cp*x_PERCRY(t) - p_gamma_p*x_PER(t) - p_gamma_pc*x_CRY(t)*x_PER(t),
    x_PERCRY'(t) = -p_gamma_bp*x_BMAL1(t)*x_PERCRY(t) - p_gamma_cp*x_PERCRY(t) + p_gamma_pc*x_CRY(t)*x_PER(t),
    y1(t) = c_BMAL1 * x_BMAL1(t),
    y2(t) = c_ROR * x_ROR(t),
    y3(t) = c_REV * x_REV(t),
    y4(t) = c_DBP * x_DBP(t),
    y5(t) = c_E4BP4 * x_E4BP4(t),
    y6(t) = c_CRY * x_CRY(t),
    y7(t) = c_PER * x_PER(t),
    y8(t) = c_PERCRY * x_PERCRY(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000839	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000839	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
