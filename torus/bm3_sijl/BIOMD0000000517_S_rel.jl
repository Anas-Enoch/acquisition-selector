ode = @ODEmodel(
    x_N0'(t) = -p_K0X*p_d0*x_N0(t)/(p_K0X + x_N3(t)) + p_r0*x_N0(t)*(1 - (x_N0(t) + x_N1(t) + x_N2(t) + x_N3(t))/p_K)*(-p_K03*p_q03/(p_K03 + x_N3(t)) - p_p01 + 1),
    x_N1'(t) = -p_K1X*p_d1*x_N1(t)/(p_K1X + x_N3(t)) + p_p01*p_r0*x_N0(t)*(1 - (x_N0(t) + x_N1(t) + x_N2(t) + x_N3(t))/p_K) + p_r1*x_N1(t)*(1 - p_p12)*(1 - (x_N0(t) + x_N1(t) + x_N2(t) + x_N3(t))/p_K),
    x_N2'(t) = -p_K2X*p_d2*x_N2(t)/(p_K2X + x_N3(t)) + p_p12*p_r1*x_N1(t)*(1 - (x_N0(t) + x_N1(t) + x_N2(t) + x_N3(t))/p_K),
    x_N3'(t) = p_K03*p_q03*p_r0*x_N0(t)*(1 - (x_N0(t) + x_N1(t) + x_N2(t) + x_N3(t))/p_K)/(p_K03 + x_N3(t)) - p_d3*x_N3(t),
    y1(t) = c_N0 * x_N0(t),
    y2(t) = c_N1 * x_N1(t),
    y3(t) = c_N2 * x_N2(t),
    y4(t) = c_N3 * x_N3(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000517	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000517	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
