ode = @ODEmodel(
    x_U'(t) = -p_alpha*x_U(t) - 2*p_gamma*x_U(t)^2,
    x_W'(t) = 2*p_alpha*x_U(t)/5 - p_beta*x_W(t) + 2*p_gamma*x_U(t)^2/5,
    y1(t) = x_U(t),
    y2(t) = x_W(t)
)
t0 = time()
res = assess_identifiability(ode)
