from datetime import timedelta

from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float32, Int64, String

user = Entity(name="user_id", join_keys=["user_id"])
plant_item = Entity(name="plant_id", join_keys=["plant_id"])

interactions_source = FileSource(
    path="data/user_plant_interactions.parquet",
    timestamp_field="event_timestamp",
)

user_plant_features = FeatureView(
    name="user_plant_features",
    entities=[user, plant_item],
    ttl=timedelta(days=90),
    schema=[
        Field(name="interaction_weight", dtype=Float32),
        Field(name="species", dtype=String),
        Field(name="disease_label", dtype=String),
    ],
    source=interactions_source,
)

expert_source = FileSource(
    path="data/expert_disease_features.parquet",
    timestamp_field="event_timestamp",
)

expert_disease_features = FeatureView(
    name="expert_disease_features",
    entities=[Entity(name="expert_id", join_keys=["expert_id"])],
    ttl=timedelta(days=30),
    schema=[
        Field(name="avg_rating", dtype=Float32),
        Field(name="completed_cases", dtype=Int64),
        Field(name="top_disease", dtype=String),
    ],
    source=expert_source,
)
