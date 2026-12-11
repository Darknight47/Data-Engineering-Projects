
from databricks.connect import DatabricksSession

from road_weather_traffic_intelligence.silver.traffic_flow import (
    transform_traffic_flow,
)
from pyspark.sql.functions import col, count, sum as spark_sum, when, lit, expr

from road_weather_traffic_intelligence.silver.storage import (
    write_traffic_flow,
    validate_traffic_flow_target,
    TRAFFIC_FLOW_TABLE,
)


TEST_TABLE = (
    "workspace.road_weather_traffic_intelligence.silver_traffic_flow_merge_test"
)


def main():
    spark = (
        DatabricksSession.builder
        .serverless()
        .profile("DEFAULT")
        .getOrCreate()
    )

    bronze_path = (
        "/Volumes/workspace/road_weather_traffic_intelligence/"
        "bronze_raw/trafikverket/traffic_flow/"
    )

    bronze_df = (
        spark.read
        .option("multiLine", True)
        .json(bronze_path)
    )

    silver_df = transform_traffic_flow(bronze_df)

    # Pick one existing measurement
    measurement = silver_df.filter(
        col("vehicle_flow_rate") == 1080
    )

    # Simulate its original state
    initial_df = measurement.withColumn("deleted", lit(False))

    # Create the test target
    spark.sql(f"DROP TABLE IF EXISTS {TEST_TABLE}")
    write_traffic_flow(spark, initial_df, table_name=TEST_TABLE)

    # Simulate Trafikverket marking the measurement as deleted
    deleted_df = measurement.withColumn("deleted", lit(True))

    # Merge the updated record
    write_traffic_flow(spark, deleted_df, table_name=TEST_TABLE)

    # Verify the result
    result = spark.read.table(TEST_TABLE)

    assert result.count() == 1
    assert result.first().deleted is True

    print("Deletion flag successfully propagated through MERGE.")

    # duplicate_row = silver_df.filter(
    #     col("vehicle_flow_rate") == 1080
    # )
    # corrupted_target_df = silver_df.unionByName(duplicate_row)

    # spark.sql(f"DROP TABLE IF EXISTS {TEST_TABLE}")

    # spark.sql(f"DROP TABLE IF EXISTS {TEST_TABLE}")

    # (
    #     corrupted_target_df.write
    #     .format("delta")
    #     .mode("overwrite")
    #     .saveAsTable(TEST_TABLE)
    # )

    # # Record the target's row count before attempting the write
    # rows_before = spark.read.table(TEST_TABLE).count()

    # # Try writing valid source data into the corrupted target
    # try:
    #     write_traffic_flow(
    #         spark,
    #         silver_df,
    #         table_name=TEST_TABLE,
    #     )
    # except ValueError as e:
    #     print("MERGE correctly blocked:", e)
    # else:
    #     raise AssertionError(
    #         "write_traffic_flow did not reject the corrupted target!"
    #     )

    # # Verify that the target was not modified
    # rows_after = spark.read.table(TEST_TABLE).count()

    # assert rows_after == rows_before

    # print("Target unchanged after rejected MERGE:", rows_after)
    
    # # Start clean so we can test the initial table creation
    # spark.sql(f"DROP TABLE IF EXISTS {TEST_TABLE}")

    # # First write: table should be created
    # write_traffic_flow(spark, silver_df, table_name=TEST_TABLE)

    # first_count = spark.read.table(TEST_TABLE).count()
    # print("Rows after first write:", first_count)

    # # Second write: same data, same keys
    # write_traffic_flow(spark, silver_df, table_name=TEST_TABLE)

    # second_count = spark.read.table(TEST_TABLE).count()
    # print("Rows after second write:", second_count)

    # assert first_count == second_count, "Duplicate rows were inserted!"
    # print("Idempotency test passed!")

    # updated_silver_df = silver_df.withColumn(
    #     "average_vehicle_speed",
    #     when(
    #         col("vehicle_flow_rate") == 1080,
    #         lit(99.9)
    #     ).otherwise(col("average_vehicle_speed"))
    # )

    # write_traffic_flow(
    #     spark,
    #     updated_silver_df,
    #     table_name=TEST_TABLE
    # )

    # result = (
    #     spark.read.table(TEST_TABLE)
    #     .filter(col("vehicle_flow_rate") == 1080)
    #     .select("vehicle_flow_rate", "average_vehicle_speed")
    # )

    # result.show()

    # # Create one new measurement with a different natural key
    # new_measurement = (
    #     updated_silver_df
    #     .filter(col("vehicle_flow_rate") == 1080)
    #     .withColumn(
    #         "measurement_time",
    #         expr("measurement_time + INTERVAL 1 MINUTE")
    #     )
    # )

    # # Merge the new measurement into the existing table
    # write_traffic_flow(
    #     spark,
    #     new_measurement,
    #     table_name=TEST_TABLE
    # )

    # result_df = spark.read.table(TEST_TABLE)
    # result_df.show()
    
    # key_columns = [
    #     "traffic_site_id",
    #     "measurement_time",
    #     "vehicle_type",
    #     "specific_lane",
    #     "measurement_side",
    # ]

    # duplicate_keys = (
    #     silver_df
    #     .groupBy(*key_columns)
    #     .agg(count("*").alias("record_count"))
    #     .filter(col("record_count") > 1)
    # )

    # print("Duplicate natural keys:")
    # duplicate_keys.show(truncate=False)


    # null_checks = silver_df.select(
    #     *[
    #         spark_sum(col(c).isNull().cast("integer")).alias(c)
    #         for c in key_columns
    #     ]
    # )

    # print("NULL values in natural-key columns:")
    # null_checks.show()

    # .......................... PERSISTENCE ..........................
    # Write Silver DataFrame to Delta table
    #write_traffic_flow(spark, silver_df)

    # Read the persisted table back
    #persisted_df = spark.read.table(TRAFFIC_FLOW_TABLE)

    # print("Persisted Silver table:")
    # print("Table:", TRAFFIC_FLOW_TABLE)
    # print("Row count:", persisted_df.count())

    # persisted_df.printSchema()
    # persisted_df.show(truncate=False)

    #print("Silver schema:")
    #silver_df.printSchema()
    #print("Silver row count:", silver_df.count())
    #silver_df.show(truncate=False)


if __name__ == "__main__":
    main()
