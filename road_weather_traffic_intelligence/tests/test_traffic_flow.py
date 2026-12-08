import pytest

from factories.traffic_flow import create_bronze_traffic_flow_df

from road_weather_traffic_intelligence.silver.traffic_flow import (
    transform_traffic_flow,
)


@pytest.fixture
def traffic_flow_silver_df(spark):
    bronze_df = create_bronze_traffic_flow_df(spark)
    return transform_traffic_flow(bronze_df)


def test_transform_returns_all_measurements(traffic_flow_silver_df):
    rows = traffic_flow_silver_df.collect()

    assert len(rows) == 3
    assert {row.vehicle_flow_rate for row in rows} == {1080, 1200, 900}
    assert {row.average_vehicle_speed for row in rows} == {60.56, 65.5, 50.0}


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