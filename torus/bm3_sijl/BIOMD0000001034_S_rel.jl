ode = @ODEmodel(
    x_BCG'(t) = p_b - p_p1*x_BCG(t)*x_Effector_cells(t) - p_p2*x_BCG(t)*x_Tumor_uninfected_cells(t) - x_BCG(t),
    x_Effector_cells'(t) = p_alpha*x_Tumor_infected_cells(t) + p_p4*x_BCG(t)*x_Effector_cells(t) - p_p5*x_Effector_cells(t)*x_Tumor_infected_cells(t) - p_mu2*x_Effector_cells(t)/p_mu1,
    x_Tumor_infected_cells'(t) = p_p2*x_BCG(t)*x_Tumor_uninfected_cells(t) - p_p3*x_Effector_cells(t)*x_Tumor_infected_cells(t),
    x_Tumor_uninfected_cells'(t) = -p_p2*x_BCG(t)*x_Tumor_uninfected_cells(t) + p_r*x_Tumor_uninfected_cells(t)*(-p_beta*x_Tumor_uninfected_cells(t) + 1),
    y1(t) = c_BCG * x_BCG(t),
    y2(t) = c_Effector_cells * x_Effector_cells(t),
    y3(t) = c_Tumor_infected_cells * x_Tumor_infected_cells(t),
    y4(t) = c_Tumor_uninfected_cells * x_Tumor_uninfected_cells(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000001034	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000001034	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
