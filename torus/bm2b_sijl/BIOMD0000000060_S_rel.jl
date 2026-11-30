ode = @ODEmodel(
    x_Pc1'(t) = -(p_Closed_state_1__Ca)^(4)*p_Closed_state_1__ka_plus*x_Pc1(t) + p_Closed_state_1__ka_minus*x_Po1(t),
    x_Po2'(t) = (p_Open_state_2__Ca)^(3)*p_Open_state_2__kb_plus*x_Po1(t) - p_Open_state_2__kb_minus*x_Po2(t),
    x_Po1'(t) = p_Closed_State_2__kc_minus*x_Pc2(t) - p_Closed_State_2__kc_plus*x_Po1(t) + (p_Closed_state_1__Ca)^(4)*p_Closed_state_1__ka_plus*x_Pc1(t) - p_Closed_state_1__ka_minus*x_Po1(t) - (p_Open_state_2__Ca)^(3)*p_Open_state_2__kb_plus*x_Po1(t) + p_Open_state_2__kb_minus*x_Po2(t),
    x_Pc2'(t) = -p_Closed_State_2__kc_minus*x_Pc2(t) + p_Closed_State_2__kc_plus*x_Po1(t),
    y1(t) = c_Pc1 * x_Pc1(t),
    y2(t) = c_Po2 * x_Po2(t),
    y3(t) = c_Po1 * x_Po1(t),
    y4(t) = c_Pc2 * x_Pc2(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000060	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000060	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
