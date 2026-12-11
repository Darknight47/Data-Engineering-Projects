
from pyspark.sql import DataFrame
from delta.tables import DeltaTable
from pyspark.sql.functions import col

TRAFFIC_FLOW_TABLE = (
    "workspace.road_weather_traffic_intelligence.silver_traffic_flow"
)

TRAFFIC_FLOW_KEYS = [
    "traffic_site_id",
    "measurement_time",
    "vehicle_type",
    "specific_lane",
    "measurement_side",
]


def validate_traffic_flow_source(df: DataFrame) -> None:

    # Check for NULL values in natural-key columns
    null_condition = " OR ".join(
        [f"{key} IS NULL" for key in TRAFFIC_FLOW_KEYS]
    )

    null_keys = df.filter(null_condition)

    if null_keys.limit(1).count() > 0:
        raise ValueError(
            "TrafficFlow source contains NULL values in natural-key columns."
        )

    # Check for duplicate natural keys
    duplicate_keys = (
        df.groupBy(*TRAFFIC_FLOW_KEYS)
        .count()
        .filter(col("count") > 1)
    )

    if duplicate_keys.limit(1).count() > 0:
        raise ValueError(
            "TrafficFlow source contains duplicate natural keys."
        )

def validate_traffic_flow_target(spark, table_name: str) -> None:

    target_df = spark.read.table(table_name)

    # Check for NULL values in natural-key columns
    null_condition = " OR ".join(
        [f"{key} IS NULL" for key in TRAFFIC_FLOW_KEYS]
    )

    null_keys = target_df.filter(null_condition)

    if null_keys.limit(1).count() > 0:
        raise ValueError(
            "TrafficFlow target contains NULL values in natural-key columns."
        )

    # Check for duplicate natural keys
    duplicate_keys = (
        target_df.groupBy(*TRAFFIC_FLOW_KEYS)
        .count()
        .filter(col("count") > 1)
    )

    if duplicate_keys.limit(1).count() > 0:
        raise ValueError(
            "TrafficFlow target contains duplicate natural keys."
        )

def write_traffic_flow(
        spark, 
        df: DataFrame, 
        table_name: str = TRAFFIC_FLOW_TABLE    
    ) -> None:

    validate_traffic_flow_source(df)

    if not spark.catalog.tableExists(table_name):
        (
            df.write
            .format("delta")
            .mode("overwrite")
            .saveAsTable(table_name)
        )
        return

    validate_traffic_flow_target(spark, table_name)

    target = DeltaTable.forName(spark, table_name)

    merge_condition = " AND ".join(
        [f"target.{key} = source.{key}" for key in TRAFFIC_FLOW_KEYS]
    )

    (
        target.alias("target")
        .merge(df.alias("source"), merge_condition)
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )

