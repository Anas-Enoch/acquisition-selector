ode = @ODEmodel(
    x_x_Normal_Hematopoietic_Stem_Cell'(t) = p_a*x_x_Normal_Hematopoietic_Stem_Cell(t)/(p_b*(x_x_Normal_Hematopoietic_Stem_Cell(t) + x_y_Leukemic_Cell(t)) + 1) - p_c*x_x_Normal_Hematopoietic_Stem_Cell(t),
    x_y_Leukemic_Cell'(t) = p_A*x_y_Leukemic_Cell(t)/(p_B*(x_x_Normal_Hematopoietic_Stem_Cell(t) + x_y_Leukemic_Cell(t)) + 1) - p_C*x_y_Leukemic_Cell(t),
    y1(t) = c_x_Normal_Hematopoietic_Stem_Cell * x_x_Normal_Hematopoietic_Stem_Cell(t),
    y2(t) = c_y_Leukemic_Cell * x_y_Leukemic_Cell(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000799	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000799	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
