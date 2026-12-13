ode = @ODEmodel(
    x_STU'(t) = -p_S*p_k1*x_STU(t) + p_k10*x_STUSU(t) - p_k10r*x_STU(t)*x_SU(t) + p_k1r*x_STUS(t) + p_k3*x_STUST(t) - p_k3r*x_ST(t)*x_STU(t) - p_k4*x_STU(t) + p_k7*x_SUSTU(t) - p_k7r*x_STU(t)*x_SU(t),
    x_STUS'(t) = p_S*p_k1*x_STU(t) - p_T*p_k2*x_STUS(t) - p_U*p_k9*x_STUS(t) - p_k1r*x_STUS(t) + p_k2r*x_STUST(t) + p_k9r*x_STUSU(t),
    x_STUST'(t) = p_T*p_k2*x_STUS(t) - p_k2r*x_STUST(t) - p_k3*x_STUST(t) + p_k3r*x_ST(t)*x_STU(t),
    x_STUSU'(t) = p_U*p_k9*x_STUS(t) - p_k10*x_STUSU(t) + p_k10r*x_STU(t)*x_SU(t) - p_k9r*x_STUSU(t),
    x_SU'(t) = p_k10*x_STUSU(t) - p_k10r*x_STU(t)*x_SU(t) - p_k4*x_SU(t) - p_k5*x_ST(t)*x_SU(t) + p_k5r*x_SUST(t) + p_k7*x_SUSTU(t) - p_k7r*x_STU(t)*x_SU(t),
    x_ST'(t) = p_k3*x_STUST(t) - p_k3r*x_ST(t)*x_STU(t) - p_k4*x_ST(t) - p_k5*x_ST(t)*x_SU(t) + p_k5r*x_SUST(t),
    x_SUST'(t) = -p_U*p_k6*x_SUST(t) + p_k5*x_ST(t)*x_SU(t) - p_k5r*x_SUST(t) + p_k6r*x_SUSTU(t),
    x_SUSTU'(t) = p_U*p_k6*x_SUST(t) - p_k6r*x_SUSTU(t) - p_k7*x_SUSTU(t) + p_k7r*x_STU(t)*x_SU(t),
    y1(t) = c_STU * x_STU(t),
    y2(t) = c_STUS * x_STUS(t),
    y3(t) = c_STUST * x_STUST(t),
    y4(t) = c_STUSU * x_STUSU(t),
    y5(t) = c_SU * x_SU(t),
    y6(t) = c_ST * x_ST(t),
    y7(t) = c_SUST * x_SUST(t),
    y8(t) = c_SUSTU * x_SUSTU(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000257	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000257	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
