ode = @ODEmodel(
    x_A'(t) = p_k0 - p_Vm*x_A(t)*(x_A(t) + 1)/((p_K + x_A(t))*(x_A(t) + 1)),
    y1(t) = x_A(t)
)
t0 = time()
res = assess_identifiability(ode)
