# Data Dictionary — LA Real Estate Intelligence Platform

## Property Record (Canonical Schema)

| Field | Type | Source | Description |
|---|---|---|---|
| `apn` | STRING | LA County Assessor | Assessor Parcel Number — primary key |
| `address` | STRING | All sources | Full street address |
| `zip_code` | STRING | All sources | 5-digit ZIP |
| `property_type` | ENUM | All sources | SFR, MFR, CONDO, COMMERCIAL |
| `bedrooms` | INT | Zillow / ATTOM | Number of bedrooms |
| `bathrooms` | FLOAT | Zillow / ATTOM | Number of bathrooms (0.5 = half bath) |
| `sqft` | INT | ATTOM / Assessor | Interior square footage |
| `lot_sqft` | INT | ATTOM / Assessor | Lot size in square feet |
| `year_built` | INT | Assessor | Year of original construction |
| `price` | FLOAT | Redfin / ATTOM | Sale price or list price in USD |
| `monthly_rent` | FLOAT | Internal / Zillow | Monthly rental value |
| `transaction_date` | DATE | Redfin / ATTOM | Date of sale or listing |
| `days_on_market` | INT | Redfin | Days from list to sale |
| `latitude` | FLOAT | Zillow / ATTOM | Geographic coordinate |
| `longitude` | FLOAT | Zillow / ATTOM | Geographic coordinate |
| `school_district_rating` | FLOAT | GreatSchools API | 1–10 scale |
| `walk_score` | INT | Walk Score API | 0–100 walkability index |
| `crime_index` | FLOAT | Census / LAPD | Normalized crime rate for ZIP |

## Engineered Features (ML Inputs)

| Feature | Formula | Purpose |
|---|---|---|
| `price_per_sqft` | price / sqft | Normalize across property sizes |
| `bedroom_ratio` | bedrooms / total_rooms | Space efficiency signal |
| `property_age` | year - year_built | Depreciation proxy |
| `zip_median_price` | Percentile(0.5) by zip+type | Local market anchor |
| `price_vs_zip_median` | price / zip_median_price | Over/under relative value |
| `zip_inventory_count` | COUNT by zip+type | Supply signal |
| `zip_price_trend_6m` | % change over 6 months | Momentum signal |
| `month_sin` | sin(2π × month / 12) | Seasonal cyclical encoding |
| `month_cos` | cos(2π × month / 12) | Seasonal cyclical encoding |
| `years_since_last_sale` | current_year - last_sale_year | Turnover signal |

## S3 Partition Schema

```
s3://re-platform-lake/
├── raw/
│   └── {source}/year={YYYY}/zip={ZZZZZ}/type={TYPE}/*.parquet
├── processed/
│   └── year={YYYY}/zip={ZZZZZ}/type={TYPE}/*.parquet
└── features/
    └── year={YYYY}/zip={ZZZZZ}/type={TYPE}/*.parquet
```
