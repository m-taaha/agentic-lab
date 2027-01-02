import redis
import json

r = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)


FAKE_DATABASE = {
    101: {
        "id": 101,
        "name": "Aisha",
        "city": "Delhi"
    },
    
    102: {
            "id": 102,
            "name": "Rahul",
            "city": "Mumbai"
        },
}


# print(r.ping())
# print(FAKE_DATABASE[101])


def get_user_from_cache(user_id: int):
    cache_key = f"d3:cache:user:{user_id}"
    
    cached_value = r.get(cache_key)
    
    if cached_value is None:
        print("CACHE MISS")
        return None
    
    print("CACHE HIT")
    return json.loads(cached_value)




def get_user(user_id: int):
    # fisrst check redis
    cached_user = get_user_from_cache(user_id)
    
    if cached_user is not None:
        return cached_user
    
    # Cache miss: fetch from orginal database
    print("Fetching from database...")
    
    user = FAKE_DATABASE.get(user_id)
    
    if user is None:
        print("User not found")
        return None
    
    # save a copy in redis with 60 seconds TTL
    cache_key = f"d3:cache:user:{user_id}"
    
    r.set(
        cache_key,
        json.dumps(user),
        ex=60
    )
    print("User cached in Redis")
    return user



print("User result:", get_user(101))