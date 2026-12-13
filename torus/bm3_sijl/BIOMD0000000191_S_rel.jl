ode = @ODEmodel(
    x_ORN'(t) = p_Arginase__Vmaxarg*x_ARGin(t)/(p_Arginase__Kmarg*(1 + x_ORN(t)/p_Arginase__Kioarg) + x_ARGin(t)) - p_ODC__Vmaxodc*x_ORN(t)/(p_ODC__Kmodc + x_ORN(t)) - p_Ornithine_efflux__Vmaxefflhat*x_ORN(t)/((p_ARGex/p_Ornithine_efflux__Kmhat + 1)*(p_Ornithine_efflux__Kiornhat*(1 + x_ARGin(t)/p_Ornithine_efflux__Kmhat) + x_ORN(t))) - p_Ornithine_efflux__Vmaxeffllat*x_ORN(t)/((p_ARGex/p_Ornithine_efflux__Kmlat + 1)*(p_Ornithine_efflux__Kmeffllat*(1 + x_ARGin(t)/p_Ornithine_efflux__Kmlat) + x_ORN(t))),
    x_ARGin'(t) = p_ARGex*p_Arginine_transport__Vmaxhat/((p_ARGex + p_Arginine_transport__Kmhat)*(1 + x_ARGin(t)/p_Arginine_transport__Kmhat + x_ORN(t)/p_Arginine_transport__Kiornhat)) + p_ARGex*p_Arginine_transport__Vmaxlat/((p_ARGex + p_Arginine_transport__Kmlat)*(1 + x_ARGin(t)/p_Arginine_transport__Kmlat + x_ORN(t)/p_Arginine_transport__Kiornhat)) - p_Arginase__Vmaxarg*x_ARGin(t)/(p_Arginase__Kmarg*(1 + x_ORN(t)/p_Arginase__Kioarg) + x_ARGin(t)) - p_NOS__Vmaxnos1*x_ARGin(t)/(p_NOS__Kmnos1 + x_ARGin(t)),
    y1(t) = c_ORN * x_ORN(t),
    y2(t) = c_ARGin * x_ARGin(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000191	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000191	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
