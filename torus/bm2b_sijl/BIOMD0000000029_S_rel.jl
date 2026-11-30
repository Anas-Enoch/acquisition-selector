ode = @ODEmodel(
    x_M'(t) = p_MKP3*p_kcat7*x_MpY(t)/(p_Km7*(1 + x_M(t)/p_Km8 + x_MpY(t)/p_Km7 + x_MpT(t)/p_Km6 + x_Mpp(t)/p_Km5)) + p_MKP3*p_kcat6*x_MpT(t)/(p_Km6*(1 + x_M(t)/p_Km8 + x_MpY(t)/p_Km7 + x_MpT(t)/p_Km6 + x_Mpp(t)/p_Km5)) - p_MEK*p_kcat3*x_M(t)/(p_Km3*(1 + x_MpT(t)/p_Km4 + x_MpY(t)/p_Km2 + x_M(t)*(p_Km1 + p_Km3)/(p_Km1*p_Km3))) - p_MEK*p_kcat1*x_M(t)/(p_Km1*(1 + x_MpT(t)/p_Km4 + x_MpY(t)/p_Km2 + x_M(t)*(p_Km1 + p_Km3)/(p_Km1*p_Km3))),
    x_MpY'(t) = -p_MKP3*p_kcat7*x_MpY(t)/(p_Km7*(1 + x_M(t)/p_Km8 + x_MpY(t)/p_Km7 + x_MpT(t)/p_Km6 + x_Mpp(t)/p_Km5)) - p_MEK*p_kcat2*x_MpY(t)/(p_Km2*(1 + x_MpT(t)/p_Km4 + x_MpY(t)/p_Km2 + x_M(t)*(p_Km1 + p_Km3)/(p_Km1*p_Km3))) + p_MEK*p_kcat1*x_M(t)/(p_Km1*(1 + x_MpT(t)/p_Km4 + x_MpY(t)/p_Km2 + x_M(t)*(p_Km1 + p_Km3)/(p_Km1*p_Km3))),
    x_MpT'(t) = -p_MKP3*p_kcat6*x_MpT(t)/(p_Km6*(1 + x_M(t)/p_Km8 + x_MpY(t)/p_Km7 + x_MpT(t)/p_Km6 + x_Mpp(t)/p_Km5)) + p_MKP3*p_kcat5*x_Mpp(t)/(p_Km5*(1 + x_M(t)/p_Km8 + x_MpY(t)/p_Km7 + x_MpT(t)/p_Km6 + x_Mpp(t)/p_Km5)) - p_MEK*p_kcat4*x_MpT(t)/(p_Km4*(1 + x_MpT(t)/p_Km4 + x_MpY(t)/p_Km2 + x_M(t)*(p_Km1 + p_Km3)/(p_Km1*p_Km3))) + p_MEK*p_kcat3*x_M(t)/(p_Km3*(1 + x_MpT(t)/p_Km4 + x_MpY(t)/p_Km2 + x_M(t)*(p_Km1 + p_Km3)/(p_Km1*p_Km3))),
    x_Mpp'(t) = -p_MKP3*p_kcat5*x_Mpp(t)/(p_Km5*(1 + x_M(t)/p_Km8 + x_MpY(t)/p_Km7 + x_MpT(t)/p_Km6 + x_Mpp(t)/p_Km5)) + p_MEK*p_kcat4*x_MpT(t)/(p_Km4*(1 + x_MpT(t)/p_Km4 + x_MpY(t)/p_Km2 + x_M(t)*(p_Km1 + p_Km3)/(p_Km1*p_Km3))) + p_MEK*p_kcat2*x_MpY(t)/(p_Km2*(1 + x_MpT(t)/p_Km4 + x_MpY(t)/p_Km2 + x_M(t)*(p_Km1 + p_Km3)/(p_Km1*p_Km3))),
    y1(t) = c_M * x_M(t),
    y2(t) = c_MpY * x_MpY(t),
    y3(t) = c_MpT * x_MpT(t),
    y4(t) = c_Mpp * x_Mpp(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000029	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000029	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
