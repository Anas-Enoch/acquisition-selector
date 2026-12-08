# Descriptors of the constrained fits of the 52 cohort wells, through the authors' own code (same describe() as a02_fits.R).
# Rscript b04_describe_constrained.R <wellsB> <outB>
.libPaths(c("/home/claude/p3/rlib", .libPaths())); suppressMessages({library(sicegar); library(minpack.lm)})
args <- commandArgs(trailingOnly = TRUE); wd <- args[1]; od <- args[2]; idx <- read.csv(file.path(wd, "index.csv"), stringsAsFactors = FALSE, check.names = FALSE)
PN <- c("finalAsymptoteIntensityRatio", "maximum", "slope1Param", "midPoint1Param", "slope2Param", "midPointDistanceParam")
ff <- function(x, v) doublesigmoidalFitFormula(x, v[1], v[2], v[3], v[4], v[5], v[6])
describe <- function(fit, vN, sc) {
  d <- fit; for (i in 1:6) d[[paste0(PN[i], "_N_Estimate")]] <- vN[i]
  d$dataScalingParameters.timeRange <- sc[["timeRange"]]; d$dataScalingParameters.intensityMin <- sc[["intensityMin"]]
  d$dataScalingParameters.intensityMax <- sc[["intensityMax"]]; d$dataScalingParameters.intensityRange <- sc[["intensityRange"]]
  d <- sicegar:::doublesigmoidalRenormalizeParameters(d, TRUE); d <- parameterCalculation(d)
  raw <- as.numeric(d[, paste0(PN, "_Estimate")]); grid <- seq(0, 20, 0.5); yp <- ff(grid, raw)
  list(desc = c(slope1Param = d$slope1Param_Estimate, slope2Param = d$slope2Param_Estimate, slope1 = d$slope1, slope2 = d$slope2, A_start = yp[1], A_max = d$maximum_Estimate, A_final = d$finalAsymptoteIntensity,
                T50_1 = d$midPoint1_x, T50_2 = d$midPoint2_x - 12, T_lag_1 = d$startPoint_x, T_lag_2 = d$startDeclinePoint_x - 12, T_final_1 = d$reachMaximum_x, T_final_2 = d$endDeclinePoint_x - 12,
                Dynamic_range_1 = d$incrementTime, Dynamic_range_2 = d$decrementTime), curve = yp)
}
res <- list(); cur <- list()
for (k in seq_len(nrow(idx))) {
  wid <- idx$wid[k]; obs <- read.csv(file.path(wd, paste0(wid, "_obs.csv"))); norm <- normalizeData(data.frame(time = obs$time, intensity = obs$intensity), dataInputName = "x"); sc <- norm$dataScalingParameters
  ni <- norm$timeIntensityData
  for (tag in c("70.77", "82.1")) {
    v <- as.numeric(idx[k, paste0("th0_", tag, "_", 0:5)]); names(v) <- PN
    fit0 <- doublesigmoidalFitFunction(dataInput = norm, tryCounter = 1, startList = as.list(pmin(pmax(v, c(0, .3, .01, -.52, .01, .04) + 1e-12), c(1, 1.5, 180, 1.15, 180, .63) - 1e-12)))
    if (!fit0$isThisaFit) fit0 <- multipleFitFunction(norm, model = "doublesigmoidal", n_runs_min = 20, n_runs_max = 500)
    de <- describe(fit0, v, sc); rss <- sum((ni$intensity - ff(ni$time, v))^2)
    res[[paste(wid, tag)]] <- data.frame(wid = wid, tag = tag, rss_R = rss, t(de$desc), check.names = FALSE); cur[[paste(wid, tag)]] <- data.frame(wid = wid, tag = tag, Time = seq(0, 20, 0.5), fit = de$curve)
  }
}
write.csv(do.call(rbind, res), file.path(od, "constrained_desc.csv"), row.names = FALSE); write.csv(do.call(rbind, cur), file.path(od, "constrained_curves.csv"), row.names = FALSE); cat("described", length(res), "constrained fits\n")
