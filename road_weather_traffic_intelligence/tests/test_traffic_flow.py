import pytest

from factories.traffic_flow import create_bronze_traffic_flow_df, create_empty_bronze_traffic_flow_df

from road_weather_traffic_intelligence.silver.traffic_flow import transform_traffic_flow
from road_weather_traffic_intelligence.silver.storage import (
    validate_traffic_flow_source,
)
from pyspark.sql.functions import col, lit

# ------------------------ Fixtures ------------------------
@pytest.fixture
def traffic_flow_silver_df(spark):
    bronze_df = create_bronze_traffic_flow_df(spark)
    return transform_traffic_flow(bronze_df)

@pytest.fixture
def empty_traffic_flow_silver_df(spark):
    bronze_df = create_empty_bronze_traffic_flow_df(spark)
    return transform_traffic_flow(bronze_df)


# ------------------------ Tests ----------------------------
def test_transform_returns_all_measurements(traffic_flow_silver_df):
    rows = traffic_flow_silver_df.collect()

    assert len(rows) == 4
    assert {row.vehicle_flow_rate for row in rows} == {1080, 1200, 900, 1500}
    assert {row.average_vehicle_speed for row in rows} == {60.56, 65.5, 50.0, 70.0}


def test_transform_preserves_deleted_records(traffic_flow_silver_df):
    rows = traffic_flow_silver_df.collect()

    deleted_rows = [row for row in rows if row.deleted]

    assert len(deleted_rows) == 1
    assert deleted_rows[0].vehicle_flow_rate == 900


def test_transform_returns_expected_columns(traffic_flow_silver_df):
    expected_columns = [
        "source",
        "ingested_at",
        "site_id",
        "traffic_site_id",
        "measurement_time",
        "modified_time",
        "vehicle_type",
        "vehicle_flow_rate",
        "average_vehicle_speed",
        "measurement_period",
        "measurement_side",
        "specific_lane",
        "county_no",
        "region_id",
        "deleted",
        "geometry_wgs84",
        "geometry_sweref99tm",
    ]

    assert traffic_flow_silver_df.columns == expected_columns


def test_transform_preserves_source_metadata(traffic_flow_silver_df):
    rows = traffic_flow_silver_df.collect()

    assert all(row.source == "trafikverket" for row in rows)
    assert all(row.site_id == 40 for row in rows)
    assert all(row.traffic_site_id == 40 for row in rows)

def test_transform_returns_expected_data_types(traffic_flow_silver_df):

    expected_types = {
        "source": "string",
        "ingested_at": "timestamp",
        "site_id": "bigint",
        "traffic_site_id": "bigint",
        "measurement_time": "timestamp",
        "modified_time": "timestamp",
        "vehicle_type": "string",
        "vehicle_flow_rate": "int",
        "average_vehicle_speed": "double",
        "measurement_period": "int",
        "measurement_side": "string",
        "specific_lane": "string",
        "county_no": "bigint",
        "region_id": "bigint",
        "deleted": "boolean",
        "geometry_wgs84": "string",
        "geometry_sweref99tm": "string",
    }

    actual_types = {
        field.name: field.dataType.simpleString()
        for field in traffic_flow_silver_df.schema.fields
    }

    assert actual_types == expected_types


def test_transform_handles_empty_input(empty_traffic_flow_silver_df):

    assert empty_traffic_flow_silver_df.count() == 0

    assert empty_traffic_flow_silver_df.columns == [
        "source",
        "ingested_at",
        "site_id",
        "traffic_site_id",
        "measurement_time",
        "modified_time",
        "vehicle_type",
        "vehicle_flow_rate",
        "average_vehicle_speed",
        "measurement_period",
        "measurement_side",
        "specific_lane",
        "county_no",
        "region_id",
        "deleted",
        "geometry_wgs84",
        "geometry_sweref99tm",
    ]

def test_validate_traffic_flow_accepts_valid_source(traffic_flow_silver_df):
    validate_traffic_flow_source(traffic_flow_silver_df)


def test_validate_traffic_flow_rejects_duplicate_keys(traffic_flow_silver_df):
    duplicate_row = (
        traffic_flow_silver_df
        .filter(col("vehicle_flow_rate") == 1080)
        .withColumn("vehicle_flow_rate", lit(999))
    )

    duplicate_source = traffic_flow_silver_df.unionByName(duplicate_row)

    with pytest.raises(ValueError, match="duplicate natural keys"):
        validate_traffic_flow_source(duplicate_source)

def test_validate_traffic_flow_rejects_null_keys(traffic_flow_silver_df):
    invalid_source = traffic_flow_silver_df.withColumn(
        "vehicle_type",
        lit(None).cast("string")
    )

    with pytest.raises(ValueError, match="NULL values"):
        validate_traffic_flow_source(invalid_source)