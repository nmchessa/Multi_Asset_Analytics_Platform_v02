
# ============================================================
# Multi-Asset Portfolio Management & Analytics Platform
# Module: Independent Portfolio Model Validation
# Version: 0.2 - Work in Progress
#
# Purpose:
# Independently validate and analyse a Python-exported
# portfolio return panel.
#
# Input:
# CSV file containing:
#   - date
#   - one numeric return column per asset
#
# Methodology:
#   - Sample volatility annualised using 252 trading days
#   - Pearson correlation using complete observations
#   - Explicit data-quality validation
# ============================================================

args <- commandArgs(trailingOnly = TRUE)

if (length(args) < 1) {
  stop("Usage: Rscript portfolio_validation.R returns.csv [output.csv]")
}

output_path <- if (length(args) >= 2) args[2] else NULL
# ------------------------------------------------------------
# 1. Import data
# ------------------------------------------------------------

returns <- read.csv(
  args[1],
  check.names = FALSE,
  stringsAsFactors = FALSE
)

if (nrow(returns) < 2) {
  stop("At least two observations are required.")
}

if (!"date" %in% names(returns)) {
  stop("CSV must contain a 'date' column.")
}

asset_cols <- setdiff(names(returns), "date")

if (length(asset_cols) < 1) {
  stop("No return columns found.")
}

if (anyDuplicated(names(returns))) {
  stop("Duplicate column names detected.")
}

# ------------------------------------------------------------
# 2. Validate dates
# ------------------------------------------------------------

returns$date <- as.Date(returns$date)

if (anyNA(returns$date)) {
  stop("Invalid or missing dates detected.")
}

if (anyDuplicated(returns$date)) {
  stop("Duplicate dates detected.")
}

if (!identical(returns$date, sort(returns$date))) {
  stop("Dates must be in chronological order.")
}

# ------------------------------------------------------------
# 3. Validate numerical return data
# ------------------------------------------------------------

for (asset in asset_cols) {

  original_values <- returns[[asset]]

  numeric_values <- suppressWarnings(
    as.numeric(as.character(original_values))
  )

  invalid_conversion <- !is.na(original_values) &
    is.na(numeric_values)

  if (any(invalid_conversion)) {
    stop(paste("Non-numeric values detected in:", asset))
  }

  if (any(!is.finite(numeric_values), na.rm = TRUE)) {
    stop(paste("Infinite values detected in:", asset))
  }

  if (any(numeric_values < -1, na.rm = TRUE)) {
    stop(paste("Returns below -100% detected in:", asset))
  }

  if (sum(!is.na(numeric_values)) < 2) {
    stop(paste("Insufficient valid observations for:", asset))
  }

  returns[[asset]] <- numeric_values
}

R <- as.matrix(returns[, asset_cols, drop = FALSE])

# ------------------------------------------------------------
# 4. Data quality summary
# ------------------------------------------------------------

cat("\n============================================\n")
cat("PORTFOLIO RETURN DATA QUALITY\n")
cat("============================================\n")

cat("Total observations:", nrow(R), "\n")
cat("Number of assets:", ncol(R), "\n")
cat("Missing return observations:", sum(is.na(R)), "\n")

cat("\nValid observations by asset:\n")
print(colSums(!is.na(R)))

# ------------------------------------------------------------
# 5. Annualised historical volatility
# ------------------------------------------------------------

asset_volatility <- apply(
  R,
  2,
  function(x) sd(x, na.rm = TRUE) * sqrt(252)
)

if (any(!is.finite(asset_volatility)) ||
    any(asset_volatility <= 0)) {
  stop("Zero or invalid asset volatility detected.")
}

cat("\n============================================\n")
cat("ANNUALISED HISTORICAL VOLATILITY\n")
cat("============================================\n")

print(asset_volatility)


# ------------------------------------------------------------
# 6. Correlation and covariance analysis
# Complete observations are used consistently.
# ------------------------------------------------------------

complete_returns <- R[complete.cases(R), , drop = FALSE]

if (nrow(complete_returns) < 2) {
  stop("Insufficient complete observations for correlation.")
}

if (any(apply(complete_returns, 2, sd) == 0)) {
  stop("Zero-volatility asset in complete correlation sample.")
}

# Pearson correlation matrix
correlation_matrix <- cor(
  complete_returns,
  method = "pearson"
)

# Annualised sample covariance matrix
covariance_matrix <- cov(complete_returns) * 252

cat("\n============================================\n")
cat("CORRELATION MATRIX\n")
cat("============================================\n")

cat("Complete observations used:", nrow(complete_returns), "\n")
print(correlation_matrix)

cat("\n============================================\n")
cat("ANNUALISED COVARIANCE MATRIX\n")
cat("============================================\n")

print(covariance_matrix)

cat("\n============================================\n")
cat("VALIDATION COMPLETED SUCCESSFULLY\n")
cat("============================================\n")

# ------------------------------------------------------------
# 7. Export machine-readable validation results
# ------------------------------------------------------------

if (!is.null(output_path)) {

  # Annualised volatility
  volatility_output <- data.frame(
    Metric = "Annualised_Volatility",
    Asset_1 = names(asset_volatility),
    Asset_2 = NA_character_,
    Value = as.numeric(asset_volatility)
  )

  # Pearson correlation
  correlation_output <- as.data.frame(
    as.table(correlation_matrix)
  )

  names(correlation_output) <- c(
    "Asset_1",
    "Asset_2",
    "Value"
  )

  correlation_output$Metric <- "Pearson_Correlation"

  # Annualised covariance
  covariance_output <- as.data.frame(
    as.table(covariance_matrix)
  )

  names(covariance_output) <- c(
    "Asset_1",
    "Asset_2",
    "Value"
  )

  covariance_output$Metric <- "Annualised_Covariance"

  # Combine all validation results
  results <- rbind(
    volatility_output,
    correlation_output,
    covariance_output
  )

  results <- results[
    ,
    c("Metric", "Asset_1", "Asset_2", "Value")
  ]

  write.csv(
    results,
    output_path,
    row.names = FALSE
  )

  cat("\nResults exported to:", output_path, "\n")
}
