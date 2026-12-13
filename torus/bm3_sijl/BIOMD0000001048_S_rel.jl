ode = @ODEmodel(
    x_Ttum'(t) = p_a*p_r*x_Ttum(t)*(1 - x_Ttum(t)/p_T0) - p_b*p_kf1*x_Ttum(t) + p_kr1*x_Tplas(t),
    x_Tplas'(t) = p_b*p_kf1*x_Ttum(t) - p_c*p_d*x_Tplas(t) - p_kr1*x_Tplas(t) - p_n*(-p_b*p_kr2*x_Tnew(t) + p_kf2*x_Tplas(t)),
    x_Tnew'(t) = p_a*p_r*x_Tnew(t)*(1 - x_Tnew(t)/p_T0) - p_b*p_kr2*x_Tnew(t) + p_kf2*x_Tplas(t),
    y1(t) = c_Ttum * x_Ttum(t),
    y2(t) = c_Tplas * x_Tplas(t),
    y3(t) = c_Tnew * x_Tnew(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001048	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001048	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
