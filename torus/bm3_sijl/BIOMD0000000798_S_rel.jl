ode = @ODEmodel(
    x_S'(t) = -p_ds*x_S(t) + p_ps*x_S(t)*(p_k1 - x_S(t)),
    x_A'(t) = -p_da*x_A(t) + p_ds*x_S(t) + p_pa*x_A(t)*(p_k2 - x_A(t) - x_L(t)),
    x_D'(t) = p_da*x_A(t) - p_ud*x_D(t),
    x_L'(t) = -p_a*x_L(t)/(p_y + x_L(t)) - p_dl*x_L(t) + p_pl*x_L(t)*(p_k2 - x_A(t) - x_L(t)),
    x_T'(t) = p_dl*x_L(t) - p_ut*x_T(t),
    y1(t) = c_S * x_S(t),
    y2(t) = c_A * x_A(t),
    y3(t) = c_D * x_D(t),
    y4(t) = c_L * x_L(t),
    y5(t) = c_T * x_T(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000798	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000798	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
