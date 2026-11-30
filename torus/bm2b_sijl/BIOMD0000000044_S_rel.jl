ode = @ODEmodel(
    x_EC'(t) = -p_beta*p_vin__v1 + p_v5__K*x_Z(t) - p_vin__v0,
    x_Z'(t) = p_beta*p_vin__v1 - p_v2__Vm2*(x_Z(t))^(2)/((p_v2__K2)^(2) + (x_Z(t))^(2)) + p_v3__Vm3*(x_A(t))^(4)*(x_Y(t))^(2)*(x_Z(t))^(4)/(((p_v3__Ka)^(4) + (x_A(t))^(4))*((p_v3__Ky)^(2) + (x_Y(t))^(2))*((p_v3__Kz)^(4) + (x_Z(t))^(4))) + p_v4__Kf*x_Y(t) - p_v5__K*x_Z(t) + p_vin__v0,
    x_A'(t) = p_beta*p_v6__Vp - p_v7__Vd*(x_A(t))^(2)*(x_Z(t))^(4)/(((p_v7__Kd)^(4) + (x_Z(t))^(4))*((p_v7__Kp)^(2) + (x_A(t))^(2))) - p_v8__epsilon*x_A(t),
    x_Y'(t) = p_v2__Vm2*(x_Z(t))^(2)/((p_v2__K2)^(2) + (x_Z(t))^(2)) - p_v3__Vm3*(x_A(t))^(4)*(x_Y(t))^(2)*(x_Z(t))^(4)/(((p_v3__Ka)^(4) + (x_A(t))^(4))*((p_v3__Ky)^(2) + (x_Y(t))^(2))*((p_v3__Kz)^(4) + (x_Z(t))^(4))) - p_v4__Kf*x_Y(t),
    y1(t) = c_EC * x_EC(t),
    y2(t) = c_Z * x_Z(t),
    y3(t) = c_A * x_A(t),
    y4(t) = c_Y * x_Y(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000044	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000044	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
