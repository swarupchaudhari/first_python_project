from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum

spark = SparkSession.builder \
    .appName("SalesAnalysis") \
    .getOrCreate()

df = spark.read.csv(
    "sales.csv",
    header=True,
    inferSchema=True
)

cleaned_df = df.dropDuplicates().dropna()

result = cleaned_df.groupBy("Product") \
    .agg(sum("Sales").alias("Total_Sales"))

result.show()

result.write.mode("overwrite") \
    .parquet("output/sales_summary")

spark.stop()