ode = @ODEmodel(
    x_species_0000001'(t) = p_k1 - p_k10*x_species_0000001(t)/100 - p_k2*x_species_0000001(t)*x_species_0000002(t) - p_k3*x_species_0000001(t)*(p_species_0000016 - x_species_0000002(t)) - p_k4*x_species_0000001(t)*x_species_0000007(t) - p_k5*x_species_0000001(t)*x_species_0000006(t),
    x_species_0000002'(t) = p_k13a*(p_species_0000016 - x_species_0000002(t)) - p_k13b*x_species_0000002(t) - p_k2*x_species_0000001(t)*x_species_0000002(t) + p_k3*x_species_0000001(t)*(p_species_0000016 - x_species_0000002(t)),
    x_species_0000006'(t) = p_k10*x_species_0000001(t)/100 + p_k3*x_species_0000001(t)*(p_species_0000016 - x_species_0000002(t)) - p_k5*x_species_0000001(t)*x_species_0000006(t) - p_k6*x_species_0000002(t)*x_species_0000006(t) - p_k7*p_species_0000017*x_species_0000006(t),
    x_species_0000007'(t) = p_k17*x_species_0000011(t) - p_k18*x_species_0000007(t) - 2*p_k19*(x_species_0000007(t))^(2) - p_k4*x_species_0000001(t)*x_species_0000007(t),
    x_species_0000008'(t) = -p_k11*x_species_0000008(t) + 2*p_k5*x_species_0000001(t)*x_species_0000006(t) + 2*p_k6*x_species_0000002(t)*x_species_0000006(t) - p_k9*x_species_0000008(t),
    x_species_0000009'(t) = -p_k12*x_species_0000009(t) + p_k18*x_species_0000007(t) + p_k4*x_species_0000001(t)*x_species_0000007(t),
    x_species_0000011'(t) = p_k10*x_species_0000001(t)/100 + p_k11*x_species_0000008(t) - p_k17*x_species_0000011(t) + p_k18*x_species_0000007(t),
    y1(t) = c_species_0000001 * x_species_0000001(t),
    y2(t) = c_species_0000002 * x_species_0000002(t),
    y3(t) = c_species_0000006 * x_species_0000006(t),
    y4(t) = c_species_0000007 * x_species_0000007(t),
    y5(t) = c_species_0000008 * x_species_0000008(t),
    y6(t) = c_species_0000009 * x_species_0000009(t),
    y7(t) = c_species_0000011 * x_species_0000011(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000108	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000108	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
