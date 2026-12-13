ode = @ODEmodel(
    x_php'(t) = -p_PSA__kcatC*p_serC*x_php(t)/(p_PSA__KCphp*(1 + x_pser(t)/p_PSA__KCpser + x_php(t)/p_PSA__KCphp)) + p_PDH__kcatA*p_p3g*p_serA/(p_PDH__KAp3g*(1 + p_ser/p_PDH__KiAser)*(1 + x_php(t)/p_PDH__KAphp + p_p3g/p_PDH__KAp3g)),
    x_pser'(t) = -p_PSP__kcatB*p_serB*x_pser(t)/(p_PSP__KBpser*(1 + p_ser/p_PSP__KBser + x_pser(t)/p_PSP__KBpser)) + p_PSA__kcatC*p_serC*x_php(t)/(p_PSA__KCphp*(1 + x_pser(t)/p_PSA__KCpser + x_php(t)/p_PSA__KCphp)),
    y1(t) = c_php * x_php(t),
    y2(t) = c_pser * x_pser(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000458	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000458	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
