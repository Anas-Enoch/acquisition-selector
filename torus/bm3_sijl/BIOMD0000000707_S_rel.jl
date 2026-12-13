ode = @ODEmodel(
    x_Normal_Th_cells'(t) = -p_beta*x_Normal_Th_cells(t)*x_Pathogen_Virus(t) - p_d*x_Normal_Th_cells(t) + p_lamda,
    x_Pathogen_Virus'(t) = p_k*x_Single_Infected_Th_Cells(t) - p_u*x_Pathogen_Virus(t),
    x_Single_Infected_Th_Cells'(t) = -p_a*x_Single_Infected_Th_Cells(t) - p_alpha*x_Recombinant_Virus(t)*x_Single_Infected_Th_Cells(t) + p_beta*x_Normal_Th_cells(t)*x_Pathogen_Virus(t),
    x_Recombinant_Virus'(t) = p_c*x_Double_Infected_Th_Cells(t) - p_q*x_Recombinant_Virus(t),
    x_Double_Infected_Th_Cells'(t) = p_alpha*x_Recombinant_Virus(t)*x_Single_Infected_Th_Cells(t) - p_b*x_Double_Infected_Th_Cells(t),
    y1(t) = c_Normal_Th_cells * x_Normal_Th_cells(t),
    y2(t) = c_Pathogen_Virus * x_Pathogen_Virus(t),
    y3(t) = c_Single_Infected_Th_Cells * x_Single_Infected_Th_Cells(t),
    y4(t) = c_Recombinant_Virus * x_Recombinant_Virus(t),
    y5(t) = c_Double_Infected_Th_Cells * x_Double_Infected_Th_Cells(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000707	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000707	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
