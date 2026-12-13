ode = @ODEmodel(
    x_species_1'(t) = p_parameter_1 - p_parameter_4*x_species_1(t)*x_species_5(t) - p_parameter_5*x_species_1(t),
    x_species_2'(t) = p_parameter_2 - p_parameter_4*x_species_2(t)*x_species_5(t) - p_parameter_5*x_species_2(t),
    x_species_3'(t) = -p_parameter_3*x_species_3(t) + p_parameter_4*x_species_1(t)*x_species_5(t),
    x_species_4'(t) = -p_parameter_3*x_species_4(t) + p_parameter_4*x_species_2(t)*x_species_5(t),
    x_species_5'(t) = p_parameter_3*x_species_3(t) + p_parameter_3*x_species_4(t) - p_parameter_4*x_species_1(t)*x_species_5(t) - p_parameter_4*x_species_2(t)*x_species_5(t),
    y1(t) = c_species_1 * x_species_1(t),
    y2(t) = c_species_2 * x_species_2(t),
    y3(t) = c_species_3 * x_species_3(t),
    y4(t) = c_species_4 * x_species_4(t),
    y5(t) = c_species_5 * x_species_5(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000405	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000405	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
