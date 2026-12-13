ode = @ODEmodel(
    x_A'(t) = -p_k1*x_A(t) - 2*p_k3*x_A(t)^2,
    x_B'(t) = 2*p_k1*x_A(t)/5 - p_k2*x_B(t) + 2*p_k3*x_A(t)^2/5,
    y1(t) = x_A(t),
    y2(t) = x_B(t)
)
t0 = time()
res = assess_identifiability(ode, known_ic = [x_A])
