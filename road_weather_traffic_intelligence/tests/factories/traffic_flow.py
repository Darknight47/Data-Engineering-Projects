from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    LongType,
    ArrayType,
    IntegerType,
    DoubleType,
    BooleanType,
)


traffic_flow_schema = StructType([
    StructField("SiteId", LongType()),
    StructField("MeasurementTime", StringType()),
    StructField("ModifiedTime", StringType()),
    StructField("VehicleType", StringType()),
    StructField("VehicleFlowRate", IntegerType()),
    StructField("AverageVehicleSpeed", DoubleType()),
    StructField("MeasurementOrCalculationPeriod", IntegerType()),
    StructField("MeasurementSide", StringType()),
    StructField("SpecificLane", StringType()),
    StructField("CountyNo", LongType()),
    StructField("RegionId", LongType()),
    StructField("Deleted", BooleanType()),
    StructField(
        "Geometry",
        StructType([
            StructField("WGS84", StringType()),
            StructField("SWEREF99TM", StringType()),
        ])
    ),
])

bronze_schema = StructType([
    StructField("source", StringType()),
    StructField("ingested_at", StringType()),
    StructField("site_id", LongType()),
    StructField(
        "data",
        StructType([
            StructField(
                "RESPONSE",
                StructType([
                    StructField(
                        "RESULT",
                        ArrayType(
                            StructType([
                                StructField(
                                    "TrafficFlow",
                                    ArrayType(traffic_flow_schema)
                                )
                            ])
                        )
                    )
                ])
            )
        ])
    )
])


bronze_data = [
    {
        "source": "trafikverket",
        "ingested_at": "2026-11-26T16:01:28.291780+00:00",
        "site_id": 40,
        "data": {
            "RESPONSE": {
                "RESULT": [
                    {
                        "TrafficFlow": [
                            {
                                "SiteId": 40,
                                "MeasurementTime": "2026-11-26T17:01:00.000+01:00",
                                "ModifiedTime": "2026-11-26T16:01:08.315Z",
                                "VehicleType": "anyVehicle",
                                "VehicleFlowRate": 1080,
                                "AverageVehicleSpeed": 60.56,
                                "MeasurementOrCalculationPeriod": 60,
                                "MeasurementSide": "eastBound",
                                "SpecificLane": "lane1",
                                "CountyNo": 1,
                                "RegionId": 3,
                                "Deleted": False,
                                "Geometry": {
                                    "WGS84": "POINT (18.12303 59.30902)",
                                    "SWEREF99TM": "POINT (677773 6578630)"
                                }
                            }, # This is a second traffic flow record for the same site, with different values.
                            {
                                "SiteId": 40,
                                "MeasurementTime": "2026-11-26T17:02:00.000+01:00",
                                "ModifiedTime": "2026-11-26T17:02:08.315Z",
                                "VehicleType": "anyVehicle",
                                "VehicleFlowRate": 1200,
                                "AverageVehicleSpeed": 65.5,
                                "MeasurementOrCalculationPeriod": 60,
                                "MeasurementSide": "eastBound",
                                "SpecificLane": "lane1",
                                "CountyNo": 1,
                                "RegionId": 3,
                                "Deleted": False,
                                "Geometry": {
                                    "WGS84": "POINT (18.12303 59.30902)",
                                    "SWEREF99TM": "..."
                                }
                            }, # This is a third traffic flow record for the same site, but marked as deleted.
                            {
                                "SiteId": 40,
                                "MeasurementTime": "2026-11-26T17:03:00.000+01:00",
                                "ModifiedTime": "2026-11-26T17:03:08.315Z",
                                "VehicleType": "anyVehicle",
                                "VehicleFlowRate": 900,
                                "AverageVehicleSpeed": 50.0,
                                "MeasurementOrCalculationPeriod": 60,
                                "MeasurementSide": "eastBound",
                                "SpecificLane": "lane1",
                                "CountyNo": 1,
                                "RegionId": 3,
                                "Deleted": True,
                                "Geometry": {
                                    "WGS84": "POINT (18.12303 59.30902)",
                                    "SWEREF99TM": "COPY THE VALUE FROM AN EXISTING RECORD"
                                }
                            }
                        ]
                    },
                    {
                        "TrafficFlow": [
                            {
                                "SiteId": 40,
                                "MeasurementTime": "2026-11-26T17:04:00.000+01:00",
                                "ModifiedTime": "2026-11-26T16:04:08.315Z",
                                "VehicleType": "anyVehicle",
                                "VehicleFlowRate": 1500,
                                "AverageVehicleSpeed": 70.0,
                                "MeasurementOrCalculationPeriod": 60,
                                "MeasurementSide": "eastBound",
                                "SpecificLane": "lane1",
                                "CountyNo": 1,
                                "RegionId": 3,
                                "Deleted": False,
                                "Geometry": {
                                    "WGS84": "POINT (18.12303 59.30902)",
                                    "SWEREF99TM": "COPY YOUR EXISTING VALUE"
                                }
                            }
                        ]
                    }
                ]
            }

        }
    }
]

def create_bronze_traffic_flow_df(spark):
    return spark.createDataFrame(
        bronze_data,
        schema=bronze_schema
    )

def create_empty_bronze_traffic_flow_df(spark):
    return spark.createDataFrame([], schema=bronze_schema)