ode = @ODEmodel(
    x_Sulphate__PAPS'(t) = p_bS - p_dS*x_Sulphate__PAPS(t) - p_kS*x_Paracetamol_APAP(t)*x_Sulphate__PAPS(t),
    x_GSH'(t) = p_bG - p_dG*x_GSH(t) - p_kGSH*x_GSH(t)*x_NAPQI(t),
    x_NAPQI'(t) = p_k450*x_Paracetamol_APAP(t) - p_kGSH*x_GSH(t)*x_NAPQI(t) - p_kN*x_NAPQI(t) - p_kPSH*x_NAPQI(t),
    x_Paracetamol_APAP'(t) = -p_k450*x_Paracetamol_APAP(t) - p_kG*x_Paracetamol_APAP(t) + p_kN*x_NAPQI(t) - p_kS*x_Paracetamol_APAP(t)*x_Sulphate__PAPS(t),
    x_Protein_adducts'(t) = p_kPSH*x_NAPQI(t),
    y1(t) = c_Sulphate__PAPS * x_Sulphate__PAPS(t),
    y2(t) = c_GSH * x_GSH(t),
    y3(t) = c_NAPQI * x_NAPQI(t),
    y4(t) = c_Paracetamol_APAP * x_Paracetamol_APAP(t),
    y5(t) = c_Protein_adducts * x_Protein_adducts(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000609	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000609	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
