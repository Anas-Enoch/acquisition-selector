ode = @ODEmodel(
    x_species_0'(t) = p_parameter_10*x_species_4(t) - p_parameter_11*x_species_0(t),
    x_species_1'(t) = p_parameter_8*x_species_4(t) - p_parameter_9*x_species_1(t)*x_species_3(t),
    x_species_2'(t) = p_parameter_2*x_species_1(t) - p_parameter_3*x_species_2(t),
    x_species_3'(t) = p_parameter_6 - p_parameter_7*x_species_3(t)*x_species_6(t),
    x_species_4'(t) = p_parameter_0*x_species_6(t) - p_parameter_1*x_species_4(t),
    x_species_5'(t) = p_parameter_12*x_species_0(t) - p_parameter_13*x_species_2(t)*x_species_5(t),
    x_species_6'(t) = p_parameter_4*x_species_5(t) - p_parameter_5*x_species_2(t)*x_species_6(t),
    y1(t) = x_species_0(t),
    y2(t) = x_species_1(t),
    y3(t) = x_species_2(t),
    y4(t) = x_species_3(t),
    y5(t) = x_species_4(t),
    y6(t) = x_species_5(t),
    y7(t) = x_species_6(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000099	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000099	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
