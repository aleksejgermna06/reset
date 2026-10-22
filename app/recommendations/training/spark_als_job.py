import argparse
import json
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--interactions", required=True)
    parser.add_argument("--redis-url", default="redis://redis:6379/6")
    parser.add_argument("--rank", type=int, default=32)
    parser.add_argument("--max-iter", type=int, default=10)
    args = parser.parse_args()

    try:
        from pyspark.sql import SparkSession
        from pyspark.ml.recommendation import ALS
    except ImportError:
        print("PySpark not installed. Use als_trainer.py (implicit) instead.", file=sys.stderr)
        sys.exit(1)

    spark = SparkSession.builder.appName("PlantDetectiveALS").getOrCreate()
    df = spark.read.parquet(args.interactions)

    als = ALS(
        maxIter=args.max_iter,
        regParam=0.1,
        rank=args.rank,
        userCol="user_id",
        itemCol="plant_id_numeric",
        ratingCol="interaction_weight",
        coldStartStrategy="drop",
    )
    model = als.fit(df)
    user_factors = model.userFactors.collect()
    item_factors = model.itemFactors.collect()

    import redis

    client = redis.Redis.from_url(args.redis_url, decode_responses=True)
    pipe = client.pipeline()
    pipe.delete("als:spark:user_factors")
    for row in user_factors:
        pipe.hset("als:spark:user_factors", str(row.id), json.dumps(row.features))
    pipe.delete("als:spark:item_factors")
    for row in item_factors:
        pipe.hset("als:spark:item_factors", str(row.id), json.dumps(row.features))
    pipe.execute()

    spark.stop()
    print(f"Stored Spark ALS factors for {len(user_factors)} users, {len(item_factors)} items")


if __name__ == "__main__":
    main()
