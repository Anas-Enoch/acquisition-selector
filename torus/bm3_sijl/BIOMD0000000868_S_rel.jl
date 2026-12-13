ode = @ODEmodel(
    x_p100'(t) = -p_p100_NIK_binding__k1*x_NIK(t)*x_p100(t) + p_p100_NIK_binding__k2*x_p100_NIK(t) - p_p100_degradation__k1*x_p100(t) + p_p100_mRNA_Expressions__k1*p_p100t,
    x_p52'(t) = p_p100_processing__k1*x_p100_NIK(t) - p_p52_degradation__k1*x_p52(t),
    x_NIK'(t) = -p_p100_NIK_binding__k1*x_NIK(t)*x_p100(t) + p_p100_NIK_binding__k2*x_p100_NIK(t) + p_p100_processing__k1*x_p100_NIK(t),
    x_p100_NIK'(t) = p_p100_NIK_binding__k1*x_NIK(t)*x_p100(t) - p_p100_NIK_binding__k2*x_p100_NIK(t) - p_p100_processing__k1*x_p100_NIK(t),
    y1(t) = c_p100 * x_p100(t),
    y2(t) = c_p52 * x_p52(t),
    y3(t) = c_NIK * x_NIK(t),
    y4(t) = c_p100_NIK * x_p100_NIK(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000868	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000868	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
