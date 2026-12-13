ode = @ODEmodel(
    x_Cyclin'(t) = -p_kd*x_Cyclin(t) - p_vd*x_Active_APC(t)*x_Cyclin(t)/(p_Kd + x_Cyclin(t)) + p_vs,
    x_Active_Cdc2_kinase'(t) = -p_V2*x_Active_Cdc2_kinase(t)/(p_K1 + x_Active_Cdc2_kinase(t)) + p_Vm1*x_Cyclin(t)*(1 - x_Active_Cdc2_kinase(t))/((p_Kc + x_Cyclin(t))*(p_K1 - x_Active_Cdc2_kinase(t) + 1)),
    x_Active_APC'(t) = -p_V4*x_Active_APC(t)/(p_K4 + x_Active_APC(t)) + p_Vm3*x_Active_Cdc2_kinase(t)*(1 - x_Active_APC(t))/(p_K3 - x_Active_APC(t) + 1),
    y1(t) = c_Cyclin * x_Cyclin(t),
    y2(t) = c_Active_Cdc2_kinase * x_Active_Cdc2_kinase(t),
    y3(t) = c_Active_APC * x_Active_APC(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000944	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000944	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
