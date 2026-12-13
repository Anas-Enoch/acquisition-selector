ode = @ODEmodel(
    x_M'(t) = p_Dex - p_kmd*x_M(t) + p_kms*(x_TF(t))^(2)/((p_J)^(2) + (x_TF(t))^(2)),
    x_TF'(t) = p_chk2c*x_IC(t) + p_kcp2d*x_IC(t) - p_kica*x_CP2(t)*x_TF(t) + p_kicd*x_IC(t) + p_kp2*x_IC(t)/(p_Jp + x_CP(t) + 2*x_CP2(t) + 2*x_IC(t)),
    x_CP'(t) = -p_chk2*x_CP(t) - 2*p_ka*(x_CP(t))^(2) - p_kcpd*x_CP(t) + p_kcps*x_M(t) + 2*p_kd*x_CP2(t) - p_kp1*x_CP(t)/(p_Jp + x_CP(t) + 2*x_CP2(t) + 2*x_IC(t)),
    x_CP2'(t) = -p_chk2*x_CP2(t) + p_ka*(x_CP(t))^(2) - p_kcp2d*x_CP2(t) - p_kd*x_CP2(t) - p_kica*x_CP2(t)*x_TF(t) + p_kicd*x_IC(t) - p_kp2*x_CP2(t)/(p_Jp + x_CP(t) + 2*x_CP2(t) + 2*x_IC(t)),
    x_IC'(t) = -p_chk2c*x_IC(t) - p_kcp2d*x_IC(t) + p_kica*x_CP2(t)*x_TF(t) - p_kicd*x_IC(t) - p_kp2*x_IC(t)/(p_Jp + x_CP(t) + 2*x_CP2(t) + 2*x_IC(t)),
    y1(t) = c_M * x_M(t),
    y2(t) = c_TF * x_TF(t),
    y3(t) = c_CP * x_CP(t),
    y4(t) = c_CP2 * x_CP2(t),
    y5(t) = c_IC * x_IC(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000216	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000216	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
