ode = @ODEmodel(
    x_Cdk1CycB'(t) = -p_Adeg*x_Cdk1CycB(t) - p_Bdeg*(x_APC(t))^(10)*x_Cdk1CycB(t)/((p_EC50apc)^(10) + (x_APC(t))^(10)) + p_Ks - x_Cdk1CycB(t)*(p_Awee + p_Bwee*(p_EC50wee)^(10)/((p_EC50wee)^(10) + (x_Cdk1CycB(t))^(10))) + (p_Acdc + p_Bcdc*(x_Cdk1CycB(t))^(10)/((p_EC50cdc)^(10) + (x_Cdk1CycB(t))^(10)))*(-x_Cdk1CycB(t) + x_CycB(t)),
    x_APC'(t) = -x_APC(t)*(p_AP + p_BP*(p_EC50P)^(5)/((p_EC50P)^(5) + (x_APC(t))^(5))) + (1 - x_APC(t))*(p_AK + p_BK*(x_Cdk1CycB(t))^(5)/(320000000000*((p_EC50K)^(5) + (x_Cdk1CycB(t))^(5)/320000000000))),
    x_CycB'(t) = -p_Adeg*x_CycB(t) - p_Bdeg*(x_APC(t))^(10)*x_CycB(t)/((p_EC50apc)^(10) + (x_APC(t))^(10)) + p_Ks,
    y1(t) = c_Cdk1CycB * x_Cdk1CycB(t),
    y2(t) = c_APC * x_APC(t),
    y3(t) = c_CycB * x_CycB(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000657	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000657	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
