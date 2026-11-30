ode = @ODEmodel(
    x_EC'(t) = -p_beta*p_vin__v1 + p_v5__K*x_Z(t) - p_vin__v0,
    x_Z'(t) = p_a*p_beta*p_v3__Vm3*x_Rho(t)*(x_Y(t))^(2)*(x_Z(t))^(4)/(p_d*((p_v3__Ky)^(2) + (x_Y(t))^(2))*(p_a*(x_Z(t))^(4)/p_d + 1)) + p_beta*p_vin__v1 - p_v2__Vm2*(x_Z(t))^(2)/((p_v2__K2)^(2) + (x_Z(t))^(2)) + p_v4__Kf*x_Y(t) - p_v5__K*x_Z(t) + p_vin__v0,
    x_Rho'(t) = -p_v6__Kd*x_Rho(t)*(x_Z(t))^(4) + p_v7__Kr*(1 - x_Rho(t)),
    x_Y'(t) = -p_a*p_beta*p_v3__Vm3*x_Rho(t)*(x_Y(t))^(2)*(x_Z(t))^(4)/(p_d*((p_v3__Ky)^(2) + (x_Y(t))^(2))*(p_a*(x_Z(t))^(4)/p_d + 1)) + p_v2__Vm2*(x_Z(t))^(2)/((p_v2__K2)^(2) + (x_Z(t))^(2)) - p_v4__Kf*x_Y(t),
    x_Fraction_Inactive_Channels'(t) = p_v6__Kd*x_Rho(t)*(x_Z(t))^(4) - p_v7__Kr*(1 - x_Rho(t)),
    y1(t) = c_EC * x_EC(t),
    y2(t) = c_Z * x_Z(t),
    y3(t) = c_Rho * x_Rho(t),
    y4(t) = c_Y * x_Y(t),
    y5(t) = c_Fraction_Inactive_Channels * x_Fraction_Inactive_Channels(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000043	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000043	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
