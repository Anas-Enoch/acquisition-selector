ode = @ODEmodel(
    x_CDK2cycA'(t) = p_Activation__kb*x_CDK2cycA_star_(t) - p_Activation__kf*x_CDK2cycA(t) - p_Binding__kb*x_CDK2cycA(t) + p_Binding__kf*x_Cdk2(t)*x_CyclinA(t),
    x_CyclinA'(t) = p_Binding__kb*x_CDK2cycA(t) - p_Binding__kf*x_Cdk2(t)*x_CyclinA(t),
    x_Cdk2'(t) = p_Binding__kb*x_CDK2cycA(t) - p_Binding__kf*x_Cdk2(t)*x_CyclinA(t),
    x_CDK2cycA_star_'(t) = -p_Activation__kb*x_CDK2cycA_star_(t) + p_Activation__kf*x_CDK2cycA(t),
    y1(t) = x_CDK2cycA(t),
    y2(t) = x_CyclinA(t),
    y3(t) = x_Cdk2(t),
    y4(t) = x_CDK2cycA_star_(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000150	S_abs\t", k, "\t", v)
    end
    println(io, "BIOMD0000000150	S_abs\t__seconds__\t", round(time() - t0, digits=1))
end
