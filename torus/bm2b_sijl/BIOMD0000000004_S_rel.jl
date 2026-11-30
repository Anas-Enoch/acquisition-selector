ode = @ODEmodel(
    x_C'(t) = p_reaction1__vi - p_reaction2__kd*x_C(t) - p_reaction3__vd*x_C(t)*x_X(t)/(p_reaction3__Kd + x_C(t)),
    x_M'(t) = p_VM1*x_C(t)*x_MI(t)/((p_Kc + x_C(t))*(p_reaction4__K1 + x_MI(t))) - p_reaction5__V2*x_M(t)/(p_reaction5__K2 + x_M(t)),
    x_X'(t) = p_VM3*x_M(t)*x_XI(t)/(p_reaction6__K3 + x_XI(t)) - p_reaction7__V4*x_X(t)/(p_reaction7__K4 + x_X(t)),
    x_MI'(t) = -p_VM1*x_C(t)*x_MI(t)/((p_Kc + x_C(t))*(p_reaction4__K1 + x_MI(t))) + p_reaction5__V2*x_M(t)/(p_reaction5__K2 + x_M(t)),
    x_XI'(t) = -p_VM3*x_M(t)*x_XI(t)/(p_reaction6__K3 + x_XI(t)) + p_reaction7__V4*x_X(t)/(p_reaction7__K4 + x_X(t)),
    y1(t) = c_C * x_C(t),
    y2(t) = c_M * x_M(t),
    y3(t) = c_X * x_X(t),
    y4(t) = c_MI * x_MI(t),
    y5(t) = c_XI * x_XI(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000004	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000004	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
