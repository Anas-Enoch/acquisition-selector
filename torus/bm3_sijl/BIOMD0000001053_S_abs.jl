ode = @ODEmodel(
    x_Gp'(t) = p_Ge*p_k1*x_Gp(t) - p_k2*x_Ap(t)*x_Gp(t) - p_k4*x_Gp(t),
    x_Ai'(t) = -p_k3*x_Ai(t) + p_k5*x_Gi(t),
    x_Am'(t) = p_k3*x_Ai(t) - p_k3*x_Am(t) + p_k5*x_Gm(t),
    x_Ap'(t) = p_k3*x_Am(t) - p_k3*x_Ap(t),
    x_Gm'(t) = -p_k2*x_Am(t)*x_Gm(t) - p_k4*x_Gm(t) + p_k4*x_Gp(t) - p_k5*x_Gm(t),
    x_Gi'(t) = p_k4*x_Gm(t) - p_k5*x_Gi(t),
    y1(t) = x_Gp(t),
    y2(t) = x_Ai(t),
    y3(t) = x_Am(t),
    y4(t) = x_Ap(t),
    y5(t) = x_Gm(t),
    y6(t) = x_Gi(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001053	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000001053	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
