ode = @ODEmodel(
    x_uninfected_cancer_cells'(t) = -p_a*x_free_virus(t)*x_uninfected_cancer_cells(t) - p_d_1*x_uninfected_cancer_cells(t) - p_h_1*x_immune_cells(t)*x_uninfected_cancer_cells(t) + p_r_1*x_uninfected_cancer_cells(t)*(-x_infected_cancer_cells(t) - x_uninfected_cancer_cells(t) + 1),
    x_infected_cancer_cells'(t) = p_a*x_free_virus(t)*x_uninfected_cancer_cells(t) - p_c*x_immune_cells(t)*x_infected_cancer_cells(t) - x_infected_cancer_cells(t),
    x_free_virus'(t) = -p_a*x_free_virus(t)*x_uninfected_cancer_cells(t) + p_b*x_infected_cancer_cells(t) - p_e*x_free_virus(t) - p_h_2*x_free_virus(t)*x_immune_cells(t),
    x_immune_cells'(t) = p_m_1*x_immune_cells(t)*x_infected_cancer_cells(t) + p_m_2*x_immune_cells(t)*x_uninfected_cancer_cells(t) - p_n*x_immune_cells(t),
    y1(t) = c_uninfected_cancer_cells * x_uninfected_cancer_cells(t),
    y2(t) = c_infected_cancer_cells * x_infected_cancer_cells(t),
    y3(t) = c_free_virus * x_free_virus(t),
    y4(t) = c_immune_cells * x_immune_cells(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001035	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001035	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
