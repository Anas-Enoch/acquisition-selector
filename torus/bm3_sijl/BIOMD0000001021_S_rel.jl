ode = @ODEmodel(
    x_Target_cells'(t) = -p_Beta*x_Target_cells(t)*x_Virions(t) - p_Phi*x_IFN(t)*x_Target_cells(t) + p_Rho*x_Refractory_cells(t),
    x_Infected_cells'(t) = p_Beta*x_Target_cells(t)*x_Virions(t) - p_Delta*x_Infected_cells(t) - p_Phi*x_IFN(t)*x_Infected_cells(t) - p_k*x_Infected_cells(t),
    x_Infected_cells_antiviral'(t) = -p_Delta*x_Infected_cells_antiviral(t) + p_Phi*x_IFN(t)*x_Infected_cells(t) + p_k*x_Infected_cells(t),
    x_Refractory_cells'(t) = p_Phi*x_IFN(t)*x_Target_cells(t) - p_Rho*x_Refractory_cells(t),
    x_Virions'(t) = -p_c*x_Virions(t) + p_p*x_Infected_cells(t) + p_p*x_Infected_cells_antiviral(t)*(1 - p_f),
    x_IFN'(t) = p_Pi*p_p*(x_Infected_cells(t) + x_Infected_cells_antiviral(t)) - p_c*x_IFN(t),
    y1(t) = c_Target_cells * x_Target_cells(t),
    y2(t) = c_Infected_cells * x_Infected_cells(t),
    y3(t) = c_Infected_cells_antiviral * x_Infected_cells_antiviral(t),
    y4(t) = c_Refractory_cells * x_Refractory_cells(t),
    y5(t) = c_Virions * x_Virions(t),
    y6(t) = c_IFN * x_IFN(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001021	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001021	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
