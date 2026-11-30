
from databricks.connect import DatabricksSession

from road_weather_traffic_intelligence.silver.traffic_flow import (
    transform_traffic_flow,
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

    print("Silver schema:")
    silver_df.printSchema()

    print("Silver row count:", silver_df.count())

    silver_df.show(truncate=False)


if __name__ == "__main__":
    main()
