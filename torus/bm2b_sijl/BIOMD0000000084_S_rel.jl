ode = @ODEmodel(
    x_R'(t) = -p_v1__Vm1*x_R(t)/(p_v1__Km1 + x_R(t)) + p_v2__Vm2*x_Rin(t)/(p_v2__Km2 + x_Rin(t)),
    x_Rin'(t) = p_v1__Vm1*x_R(t)/(p_v1__Km1 + x_R(t)) - p_v2__Vm2*x_Rin(t)/(p_v2__Km2 + x_Rin(t)),
    x_x1'(t) = -p_v3__k3*x_R(t)*x_x1(t)/(p_v3__Km3 + x_x1(t)) + p_v4__Vm4*x_x1p(t)/(p_v4__Km4 + x_x1p(t)),
    x_x1p'(t) = p_v3__k3*x_R(t)*x_x1(t)/(p_v3__Km3 + x_x1(t)) - p_v4__Vm4*x_x1p(t)/(p_v4__Km4 + x_x1p(t)),
    x_x2'(t) = -p_v5__k5*x_x1p(t)*x_x2(t)/(p_v5__Km5 + x_x2(t)) + p_v6__Vm6*x_x2p(t)/(p_v6__Km6 + x_x2p(t)),
    x_x2p'(t) = p_v5__k5*x_x1p(t)*x_x2(t)/(p_v5__Km5 + x_x2(t)) - p_v6__Vm6*x_x2p(t)/(p_v6__Km6 + x_x2p(t)),
    x_x3'(t) = -p_v7__k7*x_x2p(t)*x_x3(t)/(p_v7__Km7 + x_x3(t)) + p_v8__Vm8*x_x3p(t)/(p_v8__Km8*(p_v8__Inh/p_v8__Ki8 + 1 + x_x3p(t)/p_v8__Km8)),
    x_x3p'(t) = p_v7__k7*x_x2p(t)*x_x3(t)/(p_v7__Km7 + x_x3(t)) - p_v8__Vm8*x_x3p(t)/(p_v8__Km8*(p_v8__Inh/p_v8__Ki8 + 1 + x_x3p(t)/p_v8__Km8)),
    y1(t) = c_R * x_R(t),
    y2(t) = c_Rin * x_Rin(t),
    y3(t) = c_x1 * x_x1(t),
    y4(t) = c_x1p * x_x1p(t),
    y5(t) = c_x2 * x_x2(t),
    y6(t) = c_x2p * x_x2p(t),
    y7(t) = c_x3 * x_x3(t),
    y8(t) = c_x3p * x_x3p(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000084	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000084	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
