ode = @ODEmodel(
    x_Susceptible'(t) = -p_ModelValue_6*p_ModelValue_7*x_Susceptible(t)*x_Unquarantined_Infected(t)/(p_ModelValue_13*p_ModelValue_3 + p_ModelValue_14*p_ModelValue_4 + p_ModelValue_15*p_ModelValue_5),
    x_Unquarantined_Infected'(t) = p_ModelValue_6*p_ModelValue_7*x_Susceptible(t)*x_Unquarantined_Infected(t)/(p_ModelValue_13*p_ModelValue_3 + p_ModelValue_14*p_ModelValue_4 + p_ModelValue_15*p_ModelValue_5) - x_Unquarantined_Infected(t)*(p_ModelValue_3*(p_ModelValue_0*p_ModelValue_17 + p_ModelValue_1*p_ModelValue_20 + p_ModelValue_2*p_ModelValue_23) + p_ModelValue_4*(p_ModelValue_0*p_ModelValue_26 + p_ModelValue_1*p_ModelValue_29) + p_ModelValue_5*(p_ModelValue_0*p_ModelValue_32 + p_ModelValue_1*p_ModelValue_35)),
    x_Quarantined_Infected'(t) = -x_Quarantined_Infected(t)*(p_ModelValue_8 + p_ModelValue_9*(1 - p_ModelValue_8)) + x_Unquarantined_Infected(t)*(p_ModelValue_3*(p_ModelValue_0*p_ModelValue_17 + p_ModelValue_1*p_ModelValue_20 + p_ModelValue_2*p_ModelValue_23) + p_ModelValue_4*(p_ModelValue_0*p_ModelValue_26 + p_ModelValue_1*p_ModelValue_29) + p_ModelValue_5*(p_ModelValue_0*p_ModelValue_32 + p_ModelValue_1*p_ModelValue_35)),
    x_Confirmed_Infected'(t) = x_Quarantined_Infected(t)*(p_ModelValue_8 + p_ModelValue_9*(1 - p_ModelValue_8)),
    y1(t) = c_Susceptible * x_Susceptible(t),
    y2(t) = c_Unquarantined_Infected * x_Unquarantined_Infected(t),
    y3(t) = c_Quarantined_Infected * x_Quarantined_Infected(t),
    y4(t) = c_Confirmed_Infected * x_Confirmed_Infected(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000962	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000962	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
