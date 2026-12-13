ode = @ODEmodel(
    x_C'(t) = p_a*x_C(t)*(1 - (x_C(t) + x_R(t))/p_K) - p_a0*x_C(t)*x_I(t),
    x_I'(t) = p_y*x_I(t)*(-x_I(t)/(p_Ie + p_u*x_I(t)*(x_C(t) + x_R(t)/1000)) + 1),
    x_R'(t) = -p_a0*p_f*x_I(t)*x_R(t) + p_b*x_R(t)*(1 - (x_C(t) + x_R(t))/p_K),
    y1(t) = c_C * x_C(t),
    y2(t) = c_I * x_I(t),
    y3(t) = c_R * x_R(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000752	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000752	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
