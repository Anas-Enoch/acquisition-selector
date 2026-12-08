# Independent recomputation, steps S1, S2a, S2b, and polishing of external candidates (S2c).
# Rscript a02_fits.R <wells_dir> <out_dir> [candidates.csv]
.libPaths(c("/home/claude/p3/rlib", .libPaths()))
suppressMessages({library(sicegar); library(minpack.lm)})
args <- commandArgs(trailingOnly = TRUE); wd <- args[1]; od <- args[2]
cand <- if (length(args) >= 3) read.csv(args[3]) else NULL
idx <- read.csv(file.path(wd, "index.csv"), stringsAsFactors = FALSE)
PN <- c("finalAsymptoteIntensityRatio", "maximum", "slope1Param", "midPoint1Param", "slope2Param", "midPointDistanceParam")
LB <- c(0, 0.3, 0.01, -0.52, 0.01, 0.04); UB <- c(1, 1.5, 180, 1.15, 180, 0.63)
ff <- function(x, v) doublesigmoidalFitFormula(x, v[1], v[2], v[3], v[4], v[5], v[6])
loglik <- function(v, ni) { r <- ni$intensity - ff(ni$time, v); n <- length(r); -(n/2) * (log(2*pi) + 1 + log(sum(r^2)/n)) }
polish <- function(norm, v) {           # sicegar's own optimiser from a given start, no randomisation
  v <- pmin(pmax(v, LB + 1e-12), UB - 1e-12); names(v) <- PN
  doublesigmoidalFitFunction(dataInput = norm, tryCounter = 1, startList = as.list(v))
}
describe <- function(fit, vN, sc) {     # descriptors for an arbitrary normalised vector, via the authors' own code
  d <- fit
  for (i in 1:6) d[[paste0(PN[i], "_N_Estimate")]] <- vN[i]
  d$dataScalingParameters.timeRange <- sc[["timeRange"]]; d$dataScalingParameters.intensityMin <- sc[["intensityMin"]]
  d$dataScalingParameters.intensityMax <- sc[["intensityMax"]]; d$dataScalingParameters.intensityRange <- sc[["intensityRange"]]
  d <- sicegar:::doublesigmoidalRenormalizeParameters(d, TRUE)
  d <- parameterCalculation(d)
  raw <- as.numeric(d[, paste0(PN, "_Estimate")])
  grid <- seq(0, 20, 0.5); yp <- ff(grid, raw)
  list(desc = c(slope1Param = d$slope1Param_Estimate, slope2Param = d$slope2Param_Estimate, slope1 = d$slope1, slope2 = d$slope2,
                A_start = yp[1], A_max = d$maximum_Estimate, A_final = d$finalAsymptoteIntensity,
                T50_1 = d$midPoint1_x, T50_2 = d$midPoint2_x - 12, T_lag_1 = d$startPoint_x, T_lag_2 = d$startDeclinePoint_x - 12,
                T_final_1 = d$reachMaximum_x, T_final_2 = d$endDeclinePoint_x - 12,
                Dynamic_range_1 = d$incrementTime, Dynamic_range_2 = d$decrementTime), curve = yp, raw = raw)
}
res <- list(); curves <- list()
for (k in seq_len(nrow(idx))) {
  wid <- idx$wid[k]
  obs <- read.csv(file.path(wd, paste0(wid, "_obs.csv"))); cv <- read.csv(file.path(wd, paste0(wid, "_curve.csv")))
  norm <- normalizeData(data.frame(time = obs$time, intensity = obs$intensity), dataInputName = "x"); ni <- norm$timeIntensityData
  sc <- norm$dataScalingParameters; Tm <- sc[["timeRange"]]; ymin <- sc[["intensityMin"]]; R <- sc[["intensityRange"]]
  # ---- S1: recover the deposited raw parameters from the deposited curve
  best <- NULL
  set.seed(1000 + k)
  cn <- normalizeData(data.frame(time = cv$Time, intensity = cv$P1_30_fit), dataInputName = "c")
  for (tr in 1:8) {
    m <- multipleFitFunction(cn, model = "doublesigmoidal", n_runs_min = 20, n_runs_max = 500)
    cs <- cn$dataScalingParameters
    st <- c(m$finalAsymptoteIntensityRatio_N_Estimate, m$maximum_N_Estimate * cs[["intensityRange"]] + cs[["intensityMin"]],
            m$slope1Param_N_Estimate / cs[["timeRange"]], m$midPoint1Param_N_Estimate * cs[["timeRange"]],
            m$slope2Param_N_Estimate / cs[["timeRange"]], m$midPointDistanceParam_N_Estimate * cs[["timeRange"]])
    names(st) <- PN
    f <- try(nlsLM(P1_30_fit ~ doublesigmoidalFitFormula(Time, finalAsymptoteIntensityRatio, maximum, slope1Param, midPoint1Param, slope2Param, midPointDistanceParam),
                   data = cv, start = as.list(st), lower = c(0, 0, 1e-6, -50, 1e-6, 1e-6), upper = c(1, 200, 1e4, 50, 1e4, 50),
                   control = nls.lm.control(maxiter = 1000, ftol = 1e-15, ptol = 1e-15)), silent = TRUE)
    raw <- if (inherits(f, "try-error")) st else coef(f)
    err <- max(abs(cv$P1_30_fit - ff(cv$Time, raw)))
    if (is.null(best) || err < best$err) best <- list(raw = raw, err = err)
    if (best$err < 1e-6) break
  }
  if (best$err > 1e-8) {                              # v2 recovery: four of the six raw parameters are deposited as descriptors
    dp <- read.csv(file.path(wd, paste0(wid, "_dep.csv"))); gv <- function(p) dp$Value[dp$Parameter == p]
    base <- c(gv("A_final") / gv("A_max"), gv("A_max"), gv("slope1Param"), NA, gv("slope2Param"), NA)
    gr <- expand.grid(m1 = seq(-2, 14, 0.25), L = seq(0.5, 14, 0.25))
    sse <- apply(gr, 1, function(g) { v <- base; v[4] <- g[1]; v[6] <- g[2]; sum((cv$P1_30_fit - ff(cv$Time, v))^2) })
    for (j in order(sse)[1:12]) {
      st <- base; st[4] <- gr$m1[j]; st[6] <- gr$L[j]; names(st) <- PN
      f <- try(nlsLM(P1_30_fit ~ doublesigmoidalFitFormula(Time, finalAsymptoteIntensityRatio, maximum, slope1Param, midPoint1Param, slope2Param, midPointDistanceParam),
                     data = cv, start = as.list(st), lower = c(0, 0, 1e-6, -50, 1e-6, 1e-6), upper = c(1, 200, 1e4, 50, 1e4, 50),
                     control = nls.lm.control(maxiter = 1000, ftol = 1e-15, ptol = 1e-15)), silent = TRUE)
      for (rw in list(st, if (inherits(f, "try-error")) st else coef(f))) {
        err <- max(abs(cv$P1_30_fit - ff(cv$Time, rw)))
        if (err < best$err) best <- list(raw = rw, err = err)
      }
    }
  }
  raw <- as.numeric(best$raw)
  vdep <- c(raw[1], (raw[2] - ymin) / R, raw[3] * Tm, raw[4] / Tm, raw[5] * Tm, raw[6] / Tm)
  ll_dep <- loglik(vdep, ni)
  fit0 <- polish(norm, vdep)                         # ---- S2a
  out <- function(tag, v, ll, extra = "") {
    inb <- all(v >= LB - 1e-9 & v <= UB + 1e-9)
    de <- describe(fit0, v, sc)
    curves[[paste(wid, tag)]] <<- data.frame(wid = wid, tag = tag, Time = seq(0, 20, 0.5), fit = de$curve)
    data.frame(wid = wid, tag = tag, ll = ll, in_bounds = inb, t(setNames(v, paste0(PN, "_N"))), t(de$desc), note = extra, check.names = FALSE)
  }
  rows <- list(out("deposited_recovered", vdep, ll_dep, sprintf("curve recovery max abs error %.2e pp", best$err)))
  if (fit0$isThisaFit) { v <- as.numeric(fit0[, paste0(PN, "_N_Estimate")]); rows[[length(rows) + 1]] <- out("sicegar_from_deposited", v, loglik(v, ni)) }
  set.seed(7000 + k)                                  # ---- post hoc, not in the frozen protocol: perturbed deposited starts
  for (eps in c(1e-6, 1e-4, 1e-2)) for (rep in 1:3) {
    vp <- vdep + eps * (UB - LB) * runif(6, -1, 1); p <- polish(norm, vp)
    if (p$isThisaFit) { v <- as.numeric(p[, paste0(PN, "_N_Estimate")]); rows[[length(rows) + 1]] <- out(sprintf("posthoc_perturbed_%g_%d", eps, rep), v, loglik(v, ni)) }
  }
  for (s in 1:5) {                                    # ---- S2b: the authors' exact call
    set.seed(s); m <- multipleFitFunction(norm, model = "doublesigmoidal", n_runs_min = 20, n_runs_max = 500)
    v <- as.numeric(m[, paste0(PN, "_N_Estimate")]); rows[[length(rows) + 1]] <- out(paste0("authors_call_seed", s), v, loglik(v, ni), sprintf("fits %d of %d", m$correctFit, m$totalFit))
  }
  if (!is.null(cand)) for (j in which(cand$wid == wid)) {   # ---- S2c: external candidates, polished by sicegar
    v0 <- as.numeric(cand[j, paste0(PN, "_N")]); p <- polish(norm, v0)
    if (p$isThisaFit) { v <- as.numeric(p[, paste0(PN, "_N_Estimate")]); rows[[length(rows) + 1]] <- out(paste0("python_polished_", cand$rank[j]), v, loglik(v, ni), sprintf("python ll %.4f", cand$ll[j])) }
    rows[[length(rows) + 1]] <- out(paste0("python_raw_", cand$rank[j]), v0, loglik(v0, ni))
  }
  res[[wid]] <- do.call(rbind, rows)
  cat(sprintf("%s %-9s recorded %.4f | recovered %.4f (curve err %.1e) | from-deposited %.4f | authors' call x5: %s\n", wid, idx$name[k], idx$ll_recorded[k], ll_dep, best$err,
              if (fit0$isThisaFit) rows[[2]]$ll else NA, paste(sprintf("%.2f", sapply(rows[grep("authors", sapply(rows, function(r) r$tag))], function(r) r$ll)), collapse = " ")))
}
write.csv(do.call(rbind, res), file.path(od, if (is.null(cand)) "fits_R.csv" else "fits_R_with_python.csv"), row.names = FALSE)
write.csv(do.call(rbind, curves), file.path(od, if (is.null(cand)) "curves_R.csv" else "curves_R_with_python.csv"), row.names = FALSE)
