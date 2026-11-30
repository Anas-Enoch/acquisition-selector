ode = @ODEmodel(
    x_G3P'(t) = -p_Gpp_p__V2*x_G3P(t)/(p_Gpp_p__K2g3p*(1 + x_G3P(t)/p_Gpp_p__K2g3p)*(1 + p_Gpp_p__Phi/p_Gpp_p__K2phi)) + p_Gpd_p__Vf1*(p_DHAP*p_Gpd_p__NADH - p_Gpd_p__NAD*x_G3P(t)/p_Gpd_p__Keq1)/(p_Gpd_p__K1dhap*p_Gpd_p__K1nadh*(1 + p_Gpd_p__NADH/p_Gpd_p__K1nadh + p_Gpd_p__NAD/p_Gpd_p__K1nad)*(p_DHAP/p_Gpd_p__K1dhap + 1 + x_G3P(t)/p_Gpd_p__K1g3p)*(p_Gpd_p__ADP/p_Gpd_p__K1adp + p_Gpd_p__ATP/p_Gpd_p__K1atp + p_Gpd_p__F16BP/p_Gpd_p__K1f16bp + 1)),
    y1(t) = c_G3P * x_G3P(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000076	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000076	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
