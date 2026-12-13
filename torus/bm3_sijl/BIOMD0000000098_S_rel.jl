ode = @ODEmodel(
    x_Z'(t) = -p_Vm2*(x_Z(t))^(2)/((p_K2)^(2) + (x_Z(t))^(2)) + p_Vm3*(x_Y(t))^(2)*(x_Z(t))^(4)/(((p_Ka)^(4) + (x_Z(t))^(4))*((p_Kr)^(2) + (x_Y(t))^(2))) + p_beta*p_v1 - p_k*x_Z(t) + p_kf*x_Y(t) + p_v0,
    x_Y'(t) = p_Vm2*(x_Z(t))^(2)/((p_K2)^(2) + (x_Z(t))^(2)) - p_Vm3*(x_Y(t))^(2)*(x_Z(t))^(4)/(((p_Ka)^(4) + (x_Z(t))^(4))*((p_Kr)^(2) + (x_Y(t))^(2))) - p_kf*x_Y(t),
    y1(t) = c_Z * x_Z(t),
    y2(t) = c_Y * x_Y(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000098	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000098	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
