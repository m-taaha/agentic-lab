import redis

r = redis.Redis(
    host="localhost",          # Redis server address
    port=6379,                 # Redis server port
    db=0,                      # Default logical database
    decode_responses=True      # Return strings instead of bytes
)


