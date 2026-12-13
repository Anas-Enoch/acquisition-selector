ode = @ODEmodel(
    x_Ca_cyt'(t) = p_v11__Kminus*x_CaPr(t) - p_v12__Kplus*x_Ca_cyt(t)*x_Pr(t) + p_v1__Kch*(x_Ca_cyt(t))^(2)*(x_CaER(t) - x_Ca_cyt(t))/((p_v1__K1)^(2) + (x_Ca_cyt(t))^(2)) + p_v3__Kleak*(x_CaER(t) - x_Ca_cyt(t)) - p_v5__Kpump*x_Ca_cyt(t) - p_v9__Kin*(x_Ca_cyt(t))^(8)/((p_v9__K2)^(8) + (x_Ca_cyt(t))^(8)) + x_CaM(t)*(p_v7__Km + p_v7__Kout*(x_Ca_cyt(t))^(2)/((p_v7__K3)^(2) + (x_Ca_cyt(t))^(2))),
    x_CaER'(t) = -p_v1__Kch*(x_Ca_cyt(t))^(2)*(x_CaER(t) - x_Ca_cyt(t))/(4*((p_v1__K1)^(2) + (x_Ca_cyt(t))^(2))) - p_v3__Kleak*(x_CaER(t) - x_Ca_cyt(t))/4 + p_v5__Kpump*x_Ca_cyt(t)/4,
    x_CaM'(t) = p_v9__Kin*(x_Ca_cyt(t))^(8)/(4*((p_v9__K2)^(8) + (x_Ca_cyt(t))^(8))) - x_CaM(t)*(p_v7__Km + p_v7__Kout*(x_Ca_cyt(t))^(2)/((p_v7__K3)^(2) + (x_Ca_cyt(t))^(2)))/4,
    x_CaPr'(t) = -p_v11__Kminus*x_CaPr(t) + p_v12__Kplus*x_Ca_cyt(t)*x_Pr(t),
    x_Pr'(t) = p_v11__Kminus*x_CaPr(t) - p_v12__Kplus*x_Ca_cyt(t)*x_Pr(t),
    y1(t) = c_Ca_cyt * x_Ca_cyt(t),
    y2(t) = c_CaER * x_CaER(t),
    y3(t) = c_CaM * x_CaM(t),
    y4(t) = c_CaPr * x_CaPr(t),
    y5(t) = c_Pr * x_Pr(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000039	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000039	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
