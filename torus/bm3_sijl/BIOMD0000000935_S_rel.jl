ode = @ODEmodel(
    x_CDK1_active'(t) = p_a1 - p_b1*(x_APC_active(t))^(8)*x_CDK1_active(t)/((p_k1)^(8) + (x_APC_active(t))^(8)),
    x_APC_active'(t) = p_a2*(x_CDK1_active(t))^(8)*(1 - x_APC_active(t))/((p_k2)^(8) + (x_CDK1_active(t))^(8)) - p_b2*x_APC_active(t),
    y1(t) = c_CDK1_active * x_CDK1_active(t),
    y2(t) = c_APC_active * x_APC_active(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000935	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000935	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
