"""
AWS Glue PySpark Job — Feature Engineering
Reads normalized property data from S3 processed zone,
computes ML features, and writes to features/ zone.
"""

import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import functions as F
from pyspark.sql.window import Window

args = getResolvedOptions(sys.argv, ['JOB_NAME', 'year', 'output_bucket'])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

BUCKET = args['output_bucket']
YEAR   = args['year']

# ── Load processed property data ──────────────────────────────
df = spark.read.parquet(f"s3://{BUCKET}/processed/year={YEAR}/")

# ── Feature Engineering ───────────────────────────────────────

# Price per square foot
df = df.withColumn("price_per_sqft",
    F.when(F.col("sqft") > 0, F.col("price") / F.col("sqft")).otherwise(None)
)

# Bedroom ratio
df = df.withColumn("bedroom_ratio",
    F.when(F.col("total_rooms") > 0, F.col("bedrooms") / F.col("total_rooms")).otherwise(None)
)

# Property age
df = df.withColumn("property_age", F.lit(YEAR).cast("int") - F.col("year_built"))

# Zip-level median price (window function)
zip_window = Window.partitionBy("zip_code", "property_type")
df = df.withColumn("zip_median_price",
    F.percentile_approx("price", 0.5).over(zip_window)
)

# Price relative to zip median
df = df.withColumn("price_vs_zip_median",
    F.col("price") / F.col("zip_median_price")
)

# Zip inventory count
df = df.withColumn("zip_inventory_count",
    F.count("apn").over(zip_window)
)

# Month cyclical encoding (for seasonality)
df = df.withColumn("month_sin", F.sin(2 * 3.14159 * F.month("transaction_date") / 12))
df = df.withColumn("month_cos", F.cos(2 * 3.14159 * F.month("transaction_date") / 12))

# ── Write features to S3 ──────────────────────────────────────
(df.write
   .mode("overwrite")
   .partitionBy("year", "zip_code", "property_type")
   .parquet(f"s3://{BUCKET}/features/year={YEAR}/"))

job.commit()
print(f"Feature engineering complete for year={YEAR}")
