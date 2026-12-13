ode = @ODEmodel(
    x_sigb'(t) = p_IPTG*p_kbs - p_kbd*x_sigb(t) + p_kxd*x_x(t) - p_kxs*x_sigb(t) - p_kzs*x_sigb(t) + x_lacz(t)*(p_kzd + p_kzx*x_x(t)),
    x_lacz'(t) = p_kzs*x_sigb(t) - x_lacz(t)*(p_kzd + p_kzx*x_x(t)),
    x_x'(t) = -p_kxd*x_x(t) + p_kxs*x_sigb(t),
    y1(t) = c_sigb * x_sigb(t),
    y2(t) = c_lacz * x_lacz(t),
    y3(t) = c_x * x_x(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000459	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000459	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
