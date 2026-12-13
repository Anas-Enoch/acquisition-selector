ode = @ODEmodel(
    x_Osteocytes__S'(t) = p_alpha_1*x_Osteoblasts__B(t)*(1 - x_Osteocytes__S(t)/p_K_S),
    x_Pre_Osteoblasts__P'(t) = p_alpha_2*p_g_22*(x_Osteocytes__S(t))^(2)*(1 - x_Osteocytes__S(t)/p_K_S) + p_alpha_3*x_Pre_Osteoblasts__P(t)*(1 - x_Osteocytes__S(t)/p_K_S) - p_beta_1*x_Osteoclasts__C(t)*x_Pre_Osteoblasts__P(t) - p_delta*x_Pre_Osteoblasts__P(t),
    x_Osteoblasts__B'(t) = -p_alpha_1*x_Osteoblasts__B(t)*(1 - x_Osteocytes__S(t)/p_K_S) + p_beta_1*x_Osteoclasts__C(t)*x_Pre_Osteoblasts__P(t) - p_beta_2*x_Osteoblasts__B(t),
    x_Osteoclasts__C'(t) = p_alpha_4*x_Osteocytes__S(t)*x_Pre_Osteoblasts__P(t)*(1 - x_Osteocytes__S(t)/p_K_S)/(p_epsilon + x_Osteoblasts__B(t)) - p_beta_3*x_Osteoclasts__C(t),
    x_Bone_volume__z'(t) = -p_k1*x_Osteoclasts__C(t) + p_k2*x_Osteoblasts__B(t),
    y1(t) = c_Osteocytes__S * x_Osteocytes__S(t),
    y2(t) = c_Pre_Osteoblasts__P * x_Pre_Osteoblasts__P(t),
    y3(t) = c_Osteoblasts__B * x_Osteoblasts__B(t),
    y4(t) = c_Osteoclasts__C * x_Osteoclasts__C(t),
    y5(t) = c_Bone_volume__z * x_Bone_volume__z(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000721	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000721	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
