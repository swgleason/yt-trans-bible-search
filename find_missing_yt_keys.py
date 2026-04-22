from yt_json import get_all_yt_keys, get_youtube_ids_without_verses
from xref_json import find_missing_youtube_keys

missing_yt_keys = find_missing_youtube_keys(get_all_yt_keys())
empty_yt_keys = get_youtube_ids_without_verses()

# Remove empty_yt_keys from missing_yt_keys
missing_yt_keys = [key for key in missing_yt_keys if key not in empty_yt_keys]

print(len(missing_yt_keys))
