ode = @ODEmodel(
    x_M'(t) = p_MKP3*p_k4cat*x_Mp(t)/(p_Km4*(1 + x_M(t)/p_Km5 + x_Mp(t)/p_Km4 + x_Mpp(t)/p_Km3)) - p_MAPKK*p_k1cat*x_M(t)/(p_Km1*(1 + x_Mp(t)/p_Km2 + x_M(t)/p_Km1)),
    x_Mp'(t) = -p_MKP3*p_k4cat*x_Mp(t)/(p_Km4*(1 + x_M(t)/p_Km5 + x_Mp(t)/p_Km4 + x_Mpp(t)/p_Km3)) + p_MKP3*p_k3cat*x_Mpp(t)/(p_Km3*(1 + x_M(t)/p_Km5 + x_Mp(t)/p_Km4 + x_Mpp(t)/p_Km3)) - p_MAPKK*p_k2cat*x_Mp(t)/(p_Km2*(1 + x_Mp(t)/p_Km2 + x_M(t)/p_Km1)) + p_MAPKK*p_k1cat*x_M(t)/(p_Km1*(1 + x_Mp(t)/p_Km2 + x_M(t)/p_Km1)),
    x_Mpp'(t) = -p_MKP3*p_k3cat*x_Mpp(t)/(p_Km3*(1 + x_M(t)/p_Km5 + x_Mp(t)/p_Km4 + x_Mpp(t)/p_Km3)) + p_MAPKK*p_k2cat*x_Mp(t)/(p_Km2*(1 + x_Mp(t)/p_Km2 + x_M(t)/p_Km1)),
    y1(t) = c_M * x_M(t),
    y2(t) = c_Mp * x_Mp(t),
    y3(t) = c_Mpp * x_Mpp(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000027	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000027	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
