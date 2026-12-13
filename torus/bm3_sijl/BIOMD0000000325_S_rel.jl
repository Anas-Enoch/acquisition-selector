ode = @ODEmodel(
    x_R'(t) = p_BR - p_L*p_kon*x_R(t) + p_Rs*x_A(t)/(p_KD + x_A(t)) - p_kdegR*x_R(t) + p_koff*x_C(t),
    x_C'(t) = p_L*p_kon*x_R(t) - p_k1*x_C(t)*x_I(t) + p_k2*x_X(t) + p_k3*x_X(t) - p_kdegC*x_C(t) - p_koff*x_C(t),
    x_I'(t) = p_BI + p_TFs*x_A(t)/(p_KD + x_A(t)) - p_k1*x_C(t)*x_I(t) + p_k2*x_X(t) - p_kdegI*x_I(t),
    x_X'(t) = p_k1*x_C(t)*x_I(t) - p_k2*x_X(t) - p_k3*x_X(t) - p_kdegX*x_X(t),
    x_A'(t) = p_k3*x_X(t) - p_kdegA*x_A(t),
    y1(t) = c_R * x_R(t),
    y2(t) = c_C * x_C(t),
    y3(t) = c_I * x_I(t),
    y4(t) = c_X * x_X(t),
    y5(t) = c_A * x_A(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000325	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000325	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
