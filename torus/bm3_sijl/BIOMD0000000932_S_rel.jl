ode = @ODEmodel(
    x_Gp'(t) = p_GE*p_k1*x_Gp(t) - p_k2*x_A(t)*x_Gp(t) - p_k4*x_Gp(t),
    x_Gi'(t) = p_k4*x_Gp(t) - p_k5*x_Gi(t),
    x_A'(t) = -p_k3*x_A(t) + p_k5*x_Gi(t),
    x_B'(t) = p_b*x_A(t)*x_B(t)*x_Gp(t),
    y1(t) = c_Gp * x_Gp(t),
    y2(t) = c_Gi * x_Gi(t),
    y3(t) = c_A * x_A(t),
    y4(t) = c_B * x_B(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000932	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000932	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
