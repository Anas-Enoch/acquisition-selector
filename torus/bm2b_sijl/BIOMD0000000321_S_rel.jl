ode = @ODEmodel(
    x_A_dopa'(t) = -p_F_G*p_ka_b*x_A_dopa(t)*(1 - p_f_H*(p_CL_dopa0*p_f_AADC + p_CL_dopa0*p_f_COMT + p_CL_dopa0*(-p_f_AADC - p_f_COMT + 1))/p_Q) - p_ka_b*x_A_dopa(t)*(-p_F_G*(1 - p_f_H*(p_CL_dopa0*p_f_AADC + p_CL_dopa0*p_f_COMT + p_CL_dopa0*(-p_f_AADC - p_f_COMT + 1))/p_Q) + 1),
    x_C_dopa'(t) = -125*p_CL_dopa0*p_f_AADC*x_C_dopa(t)/62 - 125*p_CL_dopa0*p_f_COMT*x_C_dopa(t)/62 - 125*p_CL_dopa0*x_C_dopa(t)*(-p_f_AADC - p_f_COMT + 1)/62 + 125*p_F_G*p_ka_b*x_A_dopa(t)*(1 - p_f_H*(p_CL_dopa0*p_f_AADC + p_CL_dopa0*p_f_COMT + p_CL_dopa0*(-p_f_AADC - p_f_COMT + 1))/p_Q)/62,
    x_C_OMD'(t) = -250*p_CL_OMD*x_C_OMD(t)/49 + 250*p_CL_dopa0*p_f_COMT*x_C_dopa(t)/49,
    y1(t) = c_A_dopa * x_A_dopa(t),
    y2(t) = c_C_dopa * x_C_dopa(t),
    y3(t) = c_C_OMD * x_C_OMD(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000321	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000321	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
