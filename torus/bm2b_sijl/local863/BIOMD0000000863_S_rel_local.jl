# BM2-B amendment 3: local identifiability check of BIOMD0000000863, S_rel.
# Model block copied verbatim from ../BIOMD0000000863_S_rel.jl (frozen). Only the call differs:
# assess_local_identifiability (probabilistic, prob_threshold 0.99) instead of assess_identifiability.
# Output: true -> "locally" (locally identifiable), false -> "nonidentifiable" (hence also globally non-identifiable).
using StructuralIdentifiability
const OUTFILE = "sijl_local_results.tsv"
ode = @ODEmodel(
    x_TV'(t) = -p_alpha*x_TV(t)*(x_U(t))^(2)/(5*(p_delta)^(2)*p_tau) + p_r*x_TV(t)*(1 - x_TV(t)/p_TVmax) - x_TV(t)*(p_d0 + p_n_e*x_dTeff(t)),
    x_U'(t) = -p_tau*x_U(t),
    x_nTeff'(t) = p_kLN*(x_TV(t) + x_TVd(t))*(p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)/(((p_Ktcd)^(2) + (p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2))*(p_S_L + (x_TV(t) + x_TVd(t))*(p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)/((p_Ktcd)^(2) + (p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)))) - p_k_el*x_nTeff(t) + x_nTeff(t)*(1 - (x_TV(t) + x_TVd(t))*(p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)/(((p_Ktcd)^(2) + (p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2))*(p_S_R + (x_TV(t) + x_TVd(t))*(p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)/((p_Ktcd)^(2) + (p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)))))*(-p_kdif + p_kpro)*(-x_PDL1(t)/(1 + p_mAb/p_K_D) + 1),
    x_dTeff'(t) = -p_kapo*x_dTeff(t) + p_kdif*x_nTeff(t)*(1 - (x_TV(t) + x_TVd(t))*(p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)/(((p_Ktcd)^(2) + (p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2))*(p_S_R + (x_TV(t) + x_TVd(t))*(p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)/((p_Ktcd)^(2) + (p_d0 + p_mu*x_TVd(t)/(x_TV(t) + x_TVd(t)) + p_n_e*x_dTeff(t))^(2)))))*(-x_PDL1(t)/(1 + p_mAb/p_K_D) + 1),
    x_PDL1'(t) = -p_kpdl*x_PDL1(t) + p_kpdl*x_dTeff(t)/(p_Kpdl + x_dTeff(t)),
    x_TVd'(t) = p_alpha*x_TV(t)*(x_U(t))^(2)/(5*(p_delta)^(2)*p_tau) - p_mu*x_TVd(t),
    y1(t) = c_TV * x_TV(t),
    y2(t) = c_U * x_U(t),
    y3(t) = c_nTeff * x_nTeff(t),
    y4(t) = c_dTeff * x_dTeff(t),
    y5(t) = c_PDL1 * x_PDL1(t),
    y6(t) = c_TVd * x_TVd(t)
)
t0 = time()
res = assess_local_identifiability(ode; prob_threshold = 0.99)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "BIOMD0000000863\tS_rel\t", k, "\t", v ? "locally" : "nonidentifiable")
    end
    println(io, "BIOMD0000000863\tS_rel\t__seconds__\t", round(time() - t0, digits=1))
end
