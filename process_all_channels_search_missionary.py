import subprocess
import sys
import logging_module

def process_video(channel_id, search_query):
    try:
        subprocess.run([sys.executable, 'process_youtube_channel_search.py', channel_id, search_query])
    except subprocess.CalledProcessError as e:
        print(f"Error process_youtube_channel_search.py: {e}")

channel_queries = [
    {"channel_id": "UCy9UfOSp3F2J-9dmdZXXDyQ", "search_query": "Missionary"},
    {"channel_id": "UCTwOkBjK5QbW4Kh-EBLp_sg", "search_query": "Missionary"},
    {"channel_id": "UCa6l-T5KEgJR1N643n3rYNg", "search_query": "Missionary"},
    {"channel_id": "UC_RdUg3ZoasAQ-cDJf72RrA", "search_query": "Missionary"},
    {"channel_id": "UCZdlFUK-MKBU1npiMuzlmLQ", "search_query": "Missionary"},
    {"channel_id": "UCM1wsH7yjGYwkzhDh9VFxdQ", "search_query": "Missionary"},
    {"channel_id": "UCxAlkcI043PZItYdxOSEG6g", "search_query": "Missionary"},
    {"channel_id": "UCeeX5vuGrD6-Qko87VV2Pvw", "search_query": "Missionary"},
    {"channel_id": "UCmzsy-gfuq21gxbr1_iM1hA", "search_query": "Missionary"},
    {"channel_id": "UCBKvlvXCsmwzbN1owSJ64mQ", "search_query": "Missionary"},
    {"channel_id": "UCW7BMVPmyRsJ_IDuar3JsKA", "search_query": "Missionary"},
    {"channel_id": "UC03q5-DVd0bKwcktqNuP6aQ", "search_query": "Missionary"},
    {"channel_id": "UCKQzKNkkW_FDLLRaSdku8Tg", "search_query": "Missionary"},
    {"channel_id": "UCAEzWTGhdIvBx76w4hsuVpw", "search_query": "Missionary"},
    {"channel_id": "UCygyksJiFNwgj3CFoIm8QmA", "search_query": "Missionary"},
    {"channel_id": "UCrkVHVpGkJJLaJOrbs_cr4g", "search_query": "Missionary"},
    {"channel_id": "UC0NZ02LCfFCz1ExcDTuhIgQ", "search_query": "Missionary"},
    {"channel_id": "UCBuhL5S_iGhyRD-lOCo9NxA", "search_query": "Missionary"},
    {"channel_id": "UCuRfCfSL8d2U0PQbMKci5Ew", "search_query": "Missionary"},
    {"channel_id": "UCTaL8doYbMSa8Yf91sgCY-Q", "search_query": "Missionary"},
    {"channel_id": "UCSqnIW5tsu4P3Asi53kzbWw", "search_query": "Missionary"},
    {"channel_id": "UChS_oebGRq0NfPY3jjWwT4A", "search_query": "Missionary"},
    {"channel_id": "UCcWRHFWrIniXl-nONQcX_rA", "search_query": "Missionary"},
    {"channel_id": "UCSGo0kCWhw9A5c4FKBX2PGw", "search_query": "Missionary"},
    {"channel_id": "UCUyMPWmjlnsgiCAyDA8ehvQ", "search_query": "Missionary"},
    {"channel_id": "UCTma8wm-HvEVbpxqu-YTlAw", "search_query": "Missionary"},
    {"channel_id": "UCDrHRXwgSKdWA_yN8_iA3kA", "search_query": "Missionary"},
    {"channel_id": "UCFaxz7a5itmg8pyvo4wpraw", "search_query": "Missionary"},
    {"channel_id": "UCaLaP-Yj1XulqDHmTF0KT8g", "search_query": "Missionary"},
    {"channel_id": "UCHy8sFT0T0Y3KwlAUUIu4PQ", "search_query": "Missionary"},
    {"channel_id": "UCZ4I6qWBm_eUepbEW0oFc_g", "search_query": "Missionary"}
]

for item in channel_queries:
    channel_id = item["channel_id"]
    search_query = item["search_query"]
    process_video(channel_id, search_query)
