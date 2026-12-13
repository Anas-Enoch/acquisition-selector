ode = @ODEmodel(
    x_AprE'(t) = -p_kdeg*x_AprE(t) + p_ksyn*x_mAprE(t),
    x_DegU'(t) = -p_kdeg*x_DegU(t) + p_ksyn1*x_mDegU(t) - p_p*p_ratio*x_DegU(t) + p_q*x_DegUP(t)/p_ratio,
    x_DegUP'(t) = -2*p_ka*(x_DegUP(t))^(2) + 2*p_kd*x_Dim(t) - p_kdeg*x_DegUP(t) + p_p*p_ratio*x_DegU(t) - p_q*x_DegUP(t)/p_ratio,
    x_Dim'(t) = p_ka*(x_DegUP(t))^(2) - p_kd*x_Dim(t) - p_kdeg*x_Dim(t),
    x_mAprE'(t) = p_Kr1*(p_Irmax*(x_Dim(t))^(2)/((p_Kdim)^(2)*(1 + p_R/p_Kr + x_Dim(t)/p_Kdim + (x_Dim(t))^(2)/(p_Kdim)^(2))) + p_Iro*(1 + x_Dim(t)/p_Kdim)/(1 + p_R/p_Kr + x_Dim(t)/p_Kdim + (x_Dim(t))^(2)/(p_Kdim)^(2)))/(p_Kr1 + p_R) - p_kdegm*x_mAprE(t),
    x_mDegU'(t) = p_Imax*x_Dim(t)/(p_K + x_Dim(t)) + p_Io*p_K/(p_K + x_Dim(t)) - p_kdegm*x_mDegU(t),
    y1(t) = c_AprE * x_AprE(t),
    y2(t) = c_DegU * x_DegU(t),
    y3(t) = c_DegUP * x_DegUP(t),
    y4(t) = c_Dim * x_Dim(t),
    y5(t) = c_mAprE * x_mAprE(t),
    y6(t) = c_mDegU * x_mDegU(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000240	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000240	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
