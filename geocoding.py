import os
import json
import requests

CACHE_FILE = 'geocode_cache.json'

def _load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r') as f:
            return json.load(f)
    return {}

def _save_cache(cache):
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=2)

def geocode_address(address, api_key):
    cache = _load_cache()

    if address in cache:
        return cache[address]

    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": address, "key": api_key}
    response = requests.get(url, params=params).json()

    if response['status'] == 'OK':
        location = response['results'][0]['geometry']['location']
        cache[address] = location
        _save_cache(cache)
        return location
    else:
        print(f"Error geocoding '{address}':", response['status'])
        return None
