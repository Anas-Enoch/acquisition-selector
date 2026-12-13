ode = @ODEmodel(
    x_Z'(t) = -p_Vm2*(x_Z(t))^(2)/((p_Kp)^(2) + (x_Z(t))^(2)) + p_Vm3*(x_Y(t))^(2)*(x_Z(t))^(4)/(((p_K_A)^(4) + (x_Z(t))^(4))*((p_Kr)^(2) + (x_Y(t))^(2))) - p_k*x_Z(t) + p_kf*x_Y(t) + p_v0 + p_v1_beta,
    x_Y'(t) = p_Vm2*(x_Z(t))^(2)/((p_Kp)^(2) + (x_Z(t))^(2)) - p_Vm3*(x_Y(t))^(2)*(x_Z(t))^(4)/(((p_K_A)^(4) + (x_Z(t))^(4))*((p_Kr)^(2) + (x_Y(t))^(2))) - p_kf*x_Y(t),
    x_Wt'(t) = 0,
    x_W_star'(t) = p_vp*(p_vMK*x_Z(t)*(1 - x_W_star(t))/(p_vp*(p_Ka + x_Z(t))*(p_K1 - x_W_star(t) + 1)) - x_W_star(t)/(p_K2 + x_W_star(t)))/x_Wt(t),
    y1(t) = c_Z * x_Z(t),
    y2(t) = c_Y * x_Y(t),
    y3(t) = c_Wt * x_Wt(t),
    y4(t) = c_W_star * x_W_star(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000113	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000113	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
