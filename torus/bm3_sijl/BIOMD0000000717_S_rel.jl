ode = @ODEmodel(
    x_S_b'(t) = -9137*x_I_b(t)*x_S_b(t)/(2635182*(p_H_b + x_I_b(t))) - x_S_b(t)/730 + (412//73),
    x_I_b'(t) = 9137*x_I_b(t)*x_S_b(t)/(2635182*(p_H_b + x_I_b(t))) - 4652377*x_I_b(t)/961841430,
    x_S_h'(t) = 237*p_ModelValue_1/3650000 - x_I_b(t)*x_S_h(t)/(6159375000*(p_H_bh + x_I_b(t))) - x_S_h(t)/25258,
    x_I_a'(t) = -112500173*x_I_a(t)/2841525000000 + x_I_b(t)*x_S_h(t)/(6159375000*(p_H_bh + x_I_b(t))),
    y1(t) = c_S_b * x_S_b(t),
    y2(t) = c_I_b * x_I_b(t),
    y3(t) = c_S_h * x_S_h(t),
    y4(t) = c_I_a * x_I_a(t)
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000717	S_rel\t", k, "\t", v)
    end
    println(io, "BIOMD0000000717	S_rel\t__seconds__\t", round(time() - t0, digits=1))
end
