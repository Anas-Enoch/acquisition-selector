ode = @ODEmodel(
    x_A'(t) = -p_r1__k*x_A(t),
    x_B'(t) = p_r1__k*x_A(t) - p_k*x_B(t),
    y1(t) = x_A(t),
    y2(t) = x_B(t)
)
t0 = time()
res = assess_identifiability(ode)
