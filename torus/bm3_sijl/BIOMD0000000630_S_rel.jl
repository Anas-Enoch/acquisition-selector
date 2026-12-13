ode = @ODEmodel(
    x_species_1'(t) = -p_parameter_2*x_species_1(t) + p_reaction_13__v - p_reaction_1__k1*x_species_1(t)*x_species_3(t) - p_reaction_3__k1*x_species_1(t)*x_species_4(t),
    x_species_2'(t) = -p_parameter_1*x_species_2(t) + p_reaction_1__k1*x_species_1(t)*x_species_3(t) + p_reaction_3__k1*x_species_1(t)*x_species_4(t) - p_reaction_8__k1*p_species_5*x_species_2(t) + p_reaction_8__k2*p_species_6 + p_reaction_9__k1*p_species_6,
    x_species_3'(t) = -p_parameter_1*x_species_3(t) + p_reaction_12__v - p_reaction_2__parameter_8*(x_species_2(t))^(2)*x_species_3(t),
    x_species_4'(t) = -p_parameter_1*x_species_4(t) + p_reaction_2__parameter_8*(x_species_2(t))^(2)*x_species_3(t),
    y1(t) = c_species_1 * x_species_1(t),
    y2(t) = c_species_2 * x_species_2(t),
    y3(t) = c_species_3 * x_species_3(t),
    y4(t) = c_species_4 * x_species_4(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000630	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000630	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
