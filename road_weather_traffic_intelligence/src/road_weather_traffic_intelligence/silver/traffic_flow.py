from pyspark.sql import DataFrame
from pyspark.sql.functions import col, explode

"""
Input: A Spark DataFrame containing the raw Bronze snapshots.
Output: A flattened, cleaned, and correctly typed Spark DataFrame ready for deduplication and Delta MERGE.

The function will receive a DataFrame rather than reading directly from the Volume:
why?
- It makes the transformation reusable.
- We can test it with small DataFrames without accessing Databricks storage.
- The orchestration layer decides where Bronze data comes from.
"""
# Transformation: converts Bronze data into Silver data.
def transform_traffic_flow(bronze_df: DataFrame) -> DataFrame:
    traffic_flow_df = (
        bronze_df
        .select(
            col("source"),
            col("ingested_at"),
            col("site_id"),
            explode(col("data.RESPONSE.RESULT")).alias("result")
        )
        .select(
            "source",
            "ingested_at",
            "site_id",
            explode(col("result.TrafficFlow")).alias("traffic")
        )
        .select(
            "source",
            "ingested_at",
            "site_id",
            "traffic.*"
        )
    )

    """
    Silver schema: column selection, standardised names, and data types.
    This is where we turn the flattened source data into a consistent dataset that downstream users can work with.
    """

    traffic_silver_df = traffic_flow_df.select(
        # Ingestion metadata
        col("source"),
        col("ingested_at").cast("timestamp").alias("ingested_at"),
        col("site_id").cast("long").alias("site_id"),

        # Traffic measurement identifiers and timestamps
        col("SiteId").cast("long").alias("traffic_site_id"),
        col("MeasurementTime").cast("timestamp").alias("measurement_time"),
        col("ModifiedTime").cast("timestamp").alias("modified_time"),

        # Traffic measurements
        col("VehicleType").alias("vehicle_type"),
        col("VehicleFlowRate").cast("integer").alias("vehicle_flow_rate"),
        col("AverageVehicleSpeed").cast("double").alias("average_vehicle_speed"),
        col("MeasurementOrCalculationPeriod").cast("integer").alias("measurement_period"),

        # Measurement metadata
        col("MeasurementSide").alias("measurement_side"),
        col("SpecificLane").alias("specific_lane"),
        col("CountyNo").cast("long").alias("county_no"),
        col("RegionId").cast("long").alias("region_id"),
        col("Deleted").cast("boolean").alias("deleted"),

        # Geographic information
        col("Geometry.WGS84").alias("geometry_wgs84"),
        col("Geometry.SWEREF99TM").alias("geometry_sweref99tm")
    )

    return traffic_silver_df