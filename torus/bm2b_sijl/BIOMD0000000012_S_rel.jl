ode = @ODEmodel(
    x_PX'(t) = p_eff*x_X(t)*log(2)/p_tau_mRNA - x_PX(t)*log(2)/p_tau_prot,
    x_PY'(t) = p_eff*x_Y(t)*log(2)/p_tau_mRNA - x_PY(t)*log(2)/p_tau_prot,
    x_PZ'(t) = p_eff*x_Z(t)*log(2)/p_tau_mRNA - x_PZ(t)*log(2)/p_tau_prot,
    x_X'(t) = (p_KM)^(2)*(-60*p_ps_0 + 60*p_ps_a)/((p_KM)^(2) + (x_PZ(t))^(2)) + 60*p_ps_0 - x_X(t)*log(2)/p_tau_mRNA,
    x_Y'(t) = (p_KM)^(2)*(-60*p_ps_0 + 60*p_ps_a)/((p_KM)^(2) + (x_PX(t))^(2)) + 60*p_ps_0 - x_Y(t)*log(2)/p_tau_mRNA,
    x_Z'(t) = (p_KM)^(2)*(-60*p_ps_0 + 60*p_ps_a)/((p_KM)^(2) + (x_PY(t))^(2)) + 60*p_ps_0 - x_Z(t)*log(2)/p_tau_mRNA,
    y1(t) = c_PX * x_PX(t),
    y2(t) = c_PY * x_PY(t),
    y3(t) = c_PZ * x_PZ(t),
    y4(t) = c_X * x_X(t),
    y5(t) = c_Y * x_Y(t),
    y6(t) = c_Z * x_Z(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000012	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000012	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
