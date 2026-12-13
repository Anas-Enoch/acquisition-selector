ode = @ODEmodel(
    x_X'(t) = -p_TF_degradation__kd*x_X(t) + p_TF_synthesis_basal__Rbas + p_kf0*(x_X(t))^(2)*(p_gamma*(x_Z(t))^(4)/((p_Ka)^(4) + (x_Z(t))^(4)) + 1)/(p_Kd0/(1 + (x_Z(t))^(4)/(p_Kb)^(4)) + (x_X(t))^(2)),
    x_Y'(t) = -p_Calcium_into_cytoplasm__Vm3*(x_Y(t))^(2)*(x_Z(t))^(4)/(((p_Calcium_into_cytoplasm__K_A)^(4) + (x_Z(t))^(4))*((p_Calcium_into_cytoplasm__Kr)^(2) + (x_Y(t))^(2))) + p_Calcium_into_store__Vm2*(x_Z(t))^(2)/((p_Calcium_into_store__K2)^(2) + (x_Z(t))^(2)) - p_Leakage__k1*x_Y(t),
    x_Z'(t) = p_Calcium_Influx__v0 + p_Calcium_Influx_stimulation__beta*p_Calcium_Influx_stimulation__v1 + p_Calcium_into_cytoplasm__Vm3*(x_Y(t))^(2)*(x_Z(t))^(4)/(((p_Calcium_into_cytoplasm__K_A)^(4) + (x_Z(t))^(4))*((p_Calcium_into_cytoplasm__Kr)^(2) + (x_Y(t))^(2))) - p_Calcium_into_store__Vm2*(x_Z(t))^(2)/((p_Calcium_into_store__K2)^(2) + (x_Z(t))^(2)) + p_Leakage__k1*x_Y(t) - p_Leakage_from_cytoplasm__k*x_Z(t),
    y1(t) = c_X * x_X(t),
    y2(t) = c_Y * x_Y(t),
    y3(t) = c_Z * x_Z(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000166	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000166	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
