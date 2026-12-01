from factories.traffic_flow import create_bronze_traffic_flow_df

from road_weather_traffic_intelligence.silver.traffic_flow import (
    transform_traffic_flow,
)

def test_transform_traffic_flow(spark):

    bronze_df = create_bronze_traffic_flow_df(spark)

    result_df = transform_traffic_flow(bronze_df)

    # Check row count
    assert result_df.count() == 1

    # Check output columns
    assert len(result_df.columns) == 17
    assert "average_vehicle_speed" in result_df.columns
    assert "vehicle_flow_rate" in result_df.columns

    # Check transformed values
    row = result_df.first()

    assert row.traffic_site_id == 40
    assert row.vehicle_type == "anyVehicle"
    assert row.vehicle_flow_rate == 1080
    assert row.average_vehicle_speed == 60.56
    assert row.measurement_period == 60
    assert row.deleted is False
    assert row.geometry_wgs84 == "POINT (18.12303 59.30902)"