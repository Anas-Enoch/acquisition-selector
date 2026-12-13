ode = @ODEmodel(
    x_Rim11'(t) = -p_rim11_1__prim_11*x_Rim11(t) + p_rim11_1__urim_11*(1 - x_Rim11(t)),
    x_pUme6'(t) = p_pume6_1__pume_6*x_Rim11(t)*(1 - x_pUme6(t)) - p_pume6_1__uume_6*x_pUme6(t),
    x_pSok2'(t) = p_sok2_1__csok_2*p_sok2_1__psok_2*(1 - x_pSok2(t))/(p_sok2_1__csok_2 + x_Ime1(t)) - p_sok2_1__usok_2*x_pSok2(t),
    x_Ime1'(t) = p_ime1_1__cime_1*p_ime1_1__sime_1/(p_ime1_1__cime_1 + x_pSok2(t)) - p_ime1_1__dime_1*x_Ime1(t) - p_ime1_1__dprimeime_1*x_Ime1(t)*x_Ime2(t)/(p_ime1_1__c_1 + x_Ime1(t)) - p_ime1_1__pime_1*x_Ime1(t)*x_Rim11(t),
    x_pIme1'(t) = -p_pime1_1__dpime_1*x_pIme1(t) + p_pime1_1__pime_1*x_Ime1(t)*x_Rim11(t),
    x_Ime2'(t) = -p_ime2_1__dime_2*x_Ime2(t)/(p_ime2_1__c_3 + x_Ime2(t)) + p_ime2_1__sime_2*x_pIme1(t)*x_pUme6(t) + p_ime2_1__sprimeime_2*(x_Ime2(t))^(5)/((p_ime2_1__c_2)^(5) + (x_Ime2(t))^(5)),
    y1(t) = c_Rim11 * x_Rim11(t),
    y2(t) = c_pUme6 * x_pUme6(t),
    y3(t) = c_pSok2 * x_pSok2(t),
    y4(t) = c_Ime1 * x_Ime1(t),
    y5(t) = c_pIme1 * x_pIme1(t),
    y6(t) = c_Ime2 * x_Ime2(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000626	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000626	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
