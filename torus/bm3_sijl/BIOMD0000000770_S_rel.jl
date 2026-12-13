ode = @ODEmodel(
    x_H1'(t) = p_ah1*x_M1(t) - p_eh1*x_H1(t) + p_ph1*x_H1(t)*x_M1(t)*(1 - (x_H1(t) + x_H2(t))/p_m1),
    x_H2'(t) = p_ah2*x_M2(t) - p_eh2*x_H2(t) + p_ph2*x_H2(t)*x_M2(t)*(1 - (x_H1(t) + x_H2(t))/p_m1),
    x_M1'(t) = p_am1*x_H1(t) - p_em1*x_M1(t) + p_pm1*x_M1(t)*(1 - (x_M1(t) + x_M2(t))/p_m2) + p_rm1*x_M2(t) - p_rm2*x_M1(t),
    x_M2'(t) = p_am2*x_H2(t) - p_em2*x_M2(t) + p_pm2*x_H2(t)*x_M2(t)*(1 - (x_M1(t) + x_M2(t))/p_m2) - p_rm1*x_M2(t) + p_rm2*x_M1(t),
    y1(t) = c_H1 * x_H1(t),
    y2(t) = c_H2 * x_H2(t),
    y3(t) = c_M1 * x_M1(t),
    y4(t) = c_M2 * x_M2(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000770	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000770	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
