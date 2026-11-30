ode = @ODEmodel(
    x_C2'(t) = p_Reaction1__k6*x_M(t) - p_Reaction2__k8notP*x_C2(t) + p_Reaction3__k9*x_CP(t),
    x_CP'(t) = p_Reaction2__k8notP*x_C2(t) - p_Reaction3__k9*x_CP(t) - p_Reaction4__k3*x_CP(t)*x_Y(t),
    x_M'(t) = -p_Reaction1__k6*x_M(t) - p_Reaction5__k5notP*x_M(t) + x_pM(t)*(p_Reaction9__k4*(x_M(t))^(2)/(x_C2(t) + x_CP(t) + x_M(t) + x_pM(t))^(2) + p_Reaction9__k4prime),
    x_pM'(t) = p_Reaction4__k3*x_CP(t)*x_Y(t) + p_Reaction5__k5notP*x_M(t) - x_pM(t)*(p_Reaction9__k4*(x_M(t))^(2)/(x_C2(t) + x_CP(t) + x_M(t) + x_pM(t))^(2) + p_Reaction9__k4prime),
    x_Y'(t) = -p_Reaction4__k3*x_CP(t)*x_Y(t) + p_Reaction6__k1aa - p_Reaction7__k2*x_Y(t),
    x_YP'(t) = p_Reaction1__k6*x_M(t) - p_Reaction8__k7*x_YP(t),
    y1(t) = c_C2 * x_C2(t),
    y2(t) = c_CP * x_CP(t),
    y3(t) = c_M * x_M(t),
    y4(t) = c_pM * x_pM(t),
    y5(t) = c_Y * x_Y(t),
    y6(t) = c_YP * x_YP(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000005	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000005	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
