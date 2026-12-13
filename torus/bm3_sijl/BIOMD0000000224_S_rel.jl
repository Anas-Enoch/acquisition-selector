ode = @ODEmodel(
    x_CaI'(t) = -p_B*(x_CaI(t))^(2)/(10000*((p_k2)^(2) + (x_CaI(t))^(2)/10000)) + x_CaS(t)*(1 - x_g(t))*(p_A*(x_IP3(t))^(4)/(16*(p_k1 + x_IP3(t)/2)^(4)) + p_L),
    x_IP3'(t) = p_C*(-p_k3/((p_R + 1)*(p_k3 + x_CaI(t)/100)) + 1) - p_D*x_IP3(t)/2,
    x_CaS'(t) = p_B*(x_CaI(t))^(2)/(10000*((p_k2)^(2) + (x_CaI(t))^(2)/10000)) - x_CaS(t)*(1 - x_g(t))*(p_A*(x_IP3(t))^(4)/(16*(p_k1 + x_IP3(t)/2)^(4)) + p_L),
    x_g'(t) = p_E*(x_CaI(t))^(4)*(1 - x_g(t))/100000000 - p_F,
    y1(t) = c_CaI * x_CaI(t),
    y2(t) = c_IP3 * x_IP3(t),
    y3(t) = c_CaS * x_CaS(t),
    y4(t) = c_g * x_g(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000224	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000224	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
