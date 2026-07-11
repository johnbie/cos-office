# Sales Summary Report

## Overview

- **Total revenue:** $3,962.97
- **Valid orders:** 10
- **Units sold:** 20
- **Average order value:** $396.30

## Revenue by product (high → low)

| Product | Revenue | Units |
|---|---:|---:|
| Mechanical Keyboard | $2,598.00 | 2 |
| 4K Monitor | $1,047.00 | 3 |
| Webcam | $158.00 | 2 |
| USB-C Cable | $76.00 | 8 |
| Wireless Mouse | $59.97 | 3 |
| HDMI Cable | $24.00 | 2 |

## Revenue by month

| Month | Revenue |
|---|---:|
| 2026-01 | $1,387.47 |
| 2026-02 | $769.50 |
| 2026-03 | $1,806.00 |

## Top 5 customers by revenue

| Customer | Revenue |
|---|---:|
| Dave Lee | $1,997.00 |
| Bob Smith | $1,299.00 |
| Carla Diaz | $368.99 |
| Alice Nguyen | $273.98 |
| (unknown) | $24.00 |

## Data quality

- Rows read (excluding header): **16**
- Rows kept: **10**
- Duplicates removed: **1**
- Rows skipped as invalid: **6**

Skipped breakdown:

- blank row: 1
- invalid price (zero or negative): 1
- invalid quantity (blank): 1
- invalid quantity (zero or negative): 1
- missing order_id: 1
- unparseable date: 1
