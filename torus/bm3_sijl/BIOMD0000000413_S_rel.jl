ode = @ODEmodel(
    x_auxin'(t) = p_alpha_tr - p_ka*x_TIR1(t)*x_auxin(t) + p_kd*x_auxinTIR1(t) - p_mu*x_auxin(t),
    x_TIR1'(t) = -p_ka*x_TIR1(t)*x_auxin(t) + p_kd*x_auxinTIR1(t),
    x_auxinTIR1'(t) = p_ka*x_TIR1(t)*x_auxin(t) - p_kd*x_auxinTIR1(t) - p_la*x_VENUS(t)*x_auxinTIR1(t) + p_ld*x_auxinTIR1VENUS(t) + p_lm*x_auxinTIR1VENUS(t),
    x_auxinTIR1VENUS'(t) = p_la*x_VENUS(t)*x_auxinTIR1(t) - p_ld*x_auxinTIR1VENUS(t) - p_lm*x_auxinTIR1VENUS(t),
    x_VENUS'(t) = p_delta - p_la*x_VENUS(t)*x_auxinTIR1(t) - p_lambda*x_VENUS(t) + p_ld*x_auxinTIR1VENUS(t),
    y1(t) = c_auxin * x_auxin(t),
    y2(t) = c_TIR1 * x_TIR1(t),
    y3(t) = c_auxinTIR1 * x_auxinTIR1(t),
    y4(t) = c_auxinTIR1VENUS * x_auxinTIR1VENUS(t),
    y5(t) = c_VENUS * x_VENUS(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000413	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000413	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
