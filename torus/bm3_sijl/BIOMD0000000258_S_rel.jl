ode = @ODEmodel(
    x_alpha'(t) = -p_Vm1*x_alpha(t)/(p_Ks1*(1 + x_beta(t)/p_Ks3 + x_alpha(t)/p_Ks1)) + p_Vm1*p_r24*x_beta(t)/(p_Chi14*p_Ks2*(1 + x_gamma(t)/p_Ks4 + x_beta(t)/p_Ks2)),
    x_beta'(t) = -p_Vm1*p_r31*x_beta(t)/(p_Ks3*(1 + x_beta(t)/p_Ks3 + x_alpha(t)/p_Ks1)) + p_Vm1*x_alpha(t)/(p_Ks1*(1 + x_beta(t)/p_Ks3 + x_alpha(t)/p_Ks1)) + p_Vm1*x_gamma(t)/(p_Chi14*p_Ks4*(1 + x_gamma(t)/p_Ks4 + x_beta(t)/p_Ks2)) - p_Vm1*p_r24*x_beta(t)/(p_Chi14*p_Ks2*(1 + x_gamma(t)/p_Ks4 + x_beta(t)/p_Ks2)),
    x_gamma'(t) = p_Vm1*p_r31*x_beta(t)/(p_Ks3*(1 + x_beta(t)/p_Ks3 + x_alpha(t)/p_Ks1)) - p_Vm1*x_gamma(t)/(p_Chi14*p_Ks4*(1 + x_gamma(t)/p_Ks4 + x_beta(t)/p_Ks2)),
    y1(t) = c_alpha * x_alpha(t),
    y2(t) = c_beta * x_beta(t),
    y3(t) = c_gamma * x_gamma(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000258	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000258	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
