ode = @ODEmodel(
    x_T'(t) = -p_alpha*x_T(t)*x_VI(t)*(-p_c*p_n1 + 1) - p_d1*x_T(t) + p_r*x_T(t)*(1 - (x_T(t) + 1)/p_k) + p_s,
    x_I'(t) = p_alpha*x_T(t)*x_VI(t)*(-p_c*p_n1 + 1) - p_d2*x_I(t),
    x_VI'(t) = p_beta*x_I(t)*(-p_n1/2 - p_nr/2 + 1) - p_d3*x_VI(t),
    x_VNI'(t) = p_beta*x_I(t)*(p_n1/2 + p_nr/2) - p_d3*x_VNI(t),
    y1(t) = c_T * x_T(t),
    y2(t) = c_I * x_I(t),
    y3(t) = c_VI * x_VI(t),
    y4(t) = c_VNI * x_VNI(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000892	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000892	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
