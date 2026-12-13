ode = @ODEmodel(
    x_L'(t) = -p_LR_complx__k1*x_L(t)*x_R(t) + p_LR_complx__k2*x_LR(t),
    x_LR'(t) = -p_LRCA_complx__k1*x_CA(t)*x_LR(t) + p_LRCA_complx__k2*x_LRCA(t) + p_LR_complx__k1*x_L(t)*x_R(t) - p_LR_complx__k2*x_LR(t),
    x_R'(t) = -p_LR_complx__k1*x_L(t)*x_R(t) + p_LR_complx__k2*x_LR(t),
    x_CA'(t) = -p_LRCA_complx__k1*x_CA(t)*x_LR(t) + p_LRCA_complx__k2*x_LRCA(t),
    x_LRCA'(t) = p_LRCA_complx__k1*x_CA(t)*x_LR(t) - p_LRCA_complx__k2*x_LRCA(t),
    y1(t) = c_L * x_L(t),
    y2(t) = c_LR * x_LR(t),
    y3(t) = c_R * x_R(t),
    y4(t) = c_CA * x_CA(t),
    y5(t) = c_LRCA * x_LRCA(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000629	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000629	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
