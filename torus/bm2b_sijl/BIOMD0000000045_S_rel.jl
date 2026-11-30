ode = @ODEmodel(
    x_EC'(t) = -p_beta*p_vin__v1 + p_v5__K*x_Z(t) - p_vin__v0,
    x_Z'(t) = p_beta*p_v3s__Vm3s*(x_X(t))^(2)/((p_v3s__K3s)^(2) + (x_X(t))^(2)) + p_beta*p_vin__v1 - p_v2i__Vm2i*(x_Z(t))^(2)/((p_v2i__K2i)^(2) + (x_Z(t))^(2)) - p_v2s__Vm2s*(x_Z(t))^(2)/((p_v2s__K2s)^(2) + (x_Z(t))^(2)) + p_v3i__Vm3i*(x_Y(t))^(2)*(x_Z(t))^(2)/(((p_v3i__K3y)^(2) + (x_Y(t))^(2))*((p_v3i__K3z)^(2) + (x_Z(t))^(2))) + p_v4__Kf*x_Y(t) - p_v5__K*x_Z(t) + p_v6__Kf*x_X(t) + p_vin__v0,
    x_Y'(t) = p_v2i__Vm2i*(x_Z(t))^(2)/((p_v2i__K2i)^(2) + (x_Z(t))^(2)) - p_v3i__Vm3i*(x_Y(t))^(2)*(x_Z(t))^(2)/(((p_v3i__K3y)^(2) + (x_Y(t))^(2))*((p_v3i__K3z)^(2) + (x_Z(t))^(2))) - p_v4__Kf*x_Y(t),
    x_X'(t) = -p_beta*p_v3s__Vm3s*(x_X(t))^(2)/((p_v3s__K3s)^(2) + (x_X(t))^(2)) + p_v2s__Vm2s*(x_Z(t))^(2)/((p_v2s__K2s)^(2) + (x_Z(t))^(2)) - p_v6__Kf*x_X(t),
    y1(t) = c_EC * x_EC(t),
    y2(t) = c_Z * x_Z(t),
    y3(t) = c_Y * x_Y(t),
    y4(t) = c_X * x_X(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000045	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000045	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
