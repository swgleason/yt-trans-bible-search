import subprocess
import sys
import logging_module

def process_video(channel_id, search_query):
    try:
        subprocess.run([sys.executable, 'process_youtube_channel_search.py', channel_id, search_query], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error in process_youtube_channel_search.py: {e}")

def process_channel(channel_id, initial_search):
    # Perform the initial search
    process_video(channel_id, initial_search)
    
    # Additional search queries
    additional_queries = ["Missionary", "Evangelist", "Bishop", "Pastor", "David Bernard", "Scott Graham", "Darrell Johns", "Stan Gleason", "Jerry Jones", "Mark Morgan", "Terry Shock", "Chris Green", "Landon Gore", "Dillon Morgan"]
    
    # Perform additional searches
    for query in additional_queries:
        process_video(channel_id, query)

channel_queries = [
    {"channel_id": "UCW7BMVPmyRsJ_IDuar3JsKA", "search_query": "David Reever"}, # Abundant Life Church
    {"channel_id": "UCa6l-T5KEgJR1N643n3rYNg", "search_query": "Aaron Soto"}, # Apostolic Truth Church 
    {"channel_id": "UC03q5-DVd0bKwcktqNuP6aQ", "search_query": "Jack Cunningham"}, # Bible World - An Apostolic Church
    {"channel_id": "UCxAlkcI043PZItYdxOSEG6g", "search_query": "Chantry Dean"}, # Calvary Church Bentonville
    {"channel_id": "UCDvh6ImVonL7nFE9qLSPMzw", "search_query": "James Stark"}, # Calvary Columbus
    {"channel_id": "UCBuhL5S_iGhyRD-lOCo9NxA", "search_query": "Josh Carson"}, # Calvary Tabernacle 
    {"channel_id": "UCajXzCzrfBMgwABWVoFTgEg", "search_query": "Jason Sharp"}, # calvaryokc
    {"channel_id": "UCTma8wm-HvEVbpxqu-YTlAw", "search_query": "Raymond Woodward"}, # Capital Community Church
    {"channel_id": "UCJUutVfWPd0uYoPlrQAwWww", "search_query": "Kevin Allen"}, # Centerpointe Apostolic Church
    {"channel_id": "UCnKBhdFtPo1YDwP81YjEJFg", "search_query": "Roy Grant"}, # CGC Madison
    {"channel_id": "UCygyksJiFNwgj3CFoIm8QmA", "search_query": "Joe Campetella"}, # Christian Life Center
    {"channel_id": "UCSGo0kCWhw9A5c4FKBX2PGw", "search_query": "Nathaniel Haney"}, # Christian Life Center
    {"channel_id": "UCQlVENY21thSzjg5V3Uu8JA", "search_query": "Pastor"}, # Christian World Fellowship - James Dillon
    {"channel_id": "UCbqw85c9D5hTv374tkXlv-Q", "search_query": "Tom Foster"}, # Dallas First Church
    {"channel_id": "UC7pxLKkNn9BFXWbu690NFCw", "search_query": "Episode"}, # David K. Bernard
    {"channel_id": "UC7owiLki7Y8HY6LlXCdUtzA", "search_query": "Matthew Martin"}, # Dewar United Pentecostal Church
    {"channel_id": "UCStjuoJ6smPI0alYt2Y2YSA", "search_query": "Weekly PowerUP"}, # Doug Klinedinst
    {"channel_id": "UCcWRHFWrIniXl-nONQcX_rA", "search_query": "Matt Tuttle"}, # Eastgate UPC
    {"channel_id": "UCD8J3PZ1-7Kn8N_ATaBhlzQ", "search_query": "Chad Flowers"}, # Emmanuel Pentecostal Church 
    {"channel_id": "UC0NZ02LCfFCz1ExcDTuhIgQ", "search_query": "Jonathan McDonald"}, # Eureka The Pentecostal Church
    {"channel_id": "UCeeX5vuGrD6-Qko87VV2Pvw", "search_query": "Claudette Walker"}, # Faith Apostolic Church of Troy
    {"channel_id": "UCeeX5vuGrD6-Qko87VV2Pvw", "search_query": "Marvin Walker"}, # Faith Apostolic Church of Troy 
    {"channel_id": "UCoKpap_Pfycnhlz8cLGeY0Q", "search_query": "Pastor Demyan"}, # Faith Tabernacle Exeter
    {"channel_id": "UCNn3033Ox94hQ3jGwIwrVfg", "search_query": "Pastor Conner"}, # Faith Tabernacle Tucson
    {"channel_id": "UCTaL8doYbMSa8Yf91sgCY-Q", "search_query": "Kris Dillingham"}, # First Apostolic Church of Toledo
    {"channel_id": "UCwao1tkQHJVVmBGCZI3MGzA", "search_query": "Ken Gurley"}, # First Church
    {"channel_id": "UCM1wsH7yjGYwkzhDh9VFxdQ", "search_query": "Brian Kinsey"}, # First Pentecostal Church
    {"channel_id": "UCHy8sFT0T0Y3KwlAUUIu4PQ", "search_query": "Tim Zuniga"}, # Goodlettsville Pentecostal Church
    {"channel_id": "UCmD5jXtcTVgkAvEqHpYBtNQ", "search_query": "Venny Azzolini"}, # Greater Faith Apostolic Church
    {"channel_id": "UC707BUJ4MLefHK_Yh85cFOg", "search_query": "Todd Nichols"}, # Greater Faith Church
    {"channel_id": "UCKfj9uPb_M_WJDvg4oQRESg", "search_query": "Ronnie Frankens"}, # Greater Love Tabernacle
    {"channel_id": "UC18CVMF7SBlzQar1lGrQhBQ", "search_query": "Philip Spellman"}, # Harrison Hills Church
    {"channel_id": "UCUrS2wOTYI73bGgs0cUJnOw", "search_query": "Harold Linder"}, # Heavenview Media Ministries
    {"channel_id": "UChS_oebGRq0NfPY3jjWwT4A", "search_query": "Mark Brown"}, # Jesus Church of Watertown
    {"channel_id": "UCuRfCfSL8d2U0PQbMKci5Ew", "search_query": "Josh Herring"}, # Josh Herring Ministries
    {"channel_id": "UClxoCCT5w-B-ACqTSmmy0SQ", "search_query": "Damon Magee"}, # Kings Temple UPC
    {"channel_id": "UChCayTqF2IUQcEIvL_WCt9A", "search_query": "Pastor"}, # Klamath Falls UPC - Dan Tabor
    {"channel_id": "UCR43EemBZEoOfWJ9PCilKlA", "search_query": "Kevin Goodwin"}, # Landmark Church North Bend
    {"channel_id": "UCBKvlvXCsmwzbN1owSJ64mQ", "search_query": "Dannie Hood"}, # Landmark Tabernacle Official
    {"channel_id": "UCUyMPWmjlnsgiCAyDA8ehvQ", "search_query": "Pastor Blackshear"}, # Life Church Anchorage, Ak
    {"channel_id": "UCsQ9kTk-rCfD4e5oGJCDeBw", "search_query": "Ken Dillingham"}, # Lifeway Pentecostals
    {"channel_id": "UC1lPrHtB48Matk23xuSdf9Q", "search_query": "Travis Miller"}, # Living Faith Ministries - Everett
    {"channel_id": "UClKzx39rTMEFw2F6CIq8uPg", "search_query": "Pastor"}, # Living Waters Fellowship - Dallas Brock
    {"channel_id": "UC0h7fFoIGxvGtdLni6vVlkQ", "search_query": "Pastor Carter"}, # Mission Point
    {"channel_id": "UCaLaP-Yj1XulqDHmTF0KT8g", "search_query": "Tim Gaddy"}, # New Life Church Cabot
    {"channel_id": "UCy9UfOSp3F2J-9dmdZXXDyQ", "search_query": "Aaron Batchelor"}, # New Life St. Louis 
    {"channel_id": "UC9PEH99CHw5Mgof2tr5dVBQ", "search_query": "Gary Keller"}, # NLCC Lancaster
    {"channel_id": "UCu5QrfDVMq6mZXBPeRy3m2w", "search_query": "Jeff Harpole"}, # NLFterrehaute
    {"channel_id": "UC1O7odhXALWKuJMI-bRk9lQ", "search_query": "Arthur Thomas"}, # Oneness Rehoboth Apostolic Church
    {"channel_id": "UC4pMcNOkHNGum97GTub1EZA", "search_query": "Jason Dillon"}, # ParkwayChurchMadison
    {"channel_id": "UCdnDj4eV7f1IwQwNTYzNWFA", "search_query": "Kevin Leaman"}, # Saginaw Valley UPC
    {"channel_id": "UCj5Pr57KXJE0QiZQq_4iZ-Q", "search_query": "Jason Varnum"}, # Souls Harbor FPC
    {"channel_id": "UCDrHRXwgSKdWA_yN8_iA3kA", "search_query": "Robert Tisdale"}, # Tampa Life Church
    {"channel_id": "UCZ4I6qWBm_eUepbEW0oFc_g", "search_query": "Wayne Huntley"}, # TempleOfPentecost
    {"channel_id": "UCTwOkBjK5QbW4Kh-EBLp_sg", "search_query": "Aaron Bounds"}, # The Anchor Church
    {"channel_id": "UCAcSYPeLrZHt-2F5roSAoIA", "search_query": "Jonathan Haygood"}, # The Bridge Loves
    {"channel_id": "UCZdlFUK-MKBU1npiMuzlmLQ", "search_query": "Art Wilson"}, # The International Church
    {"channel_id": "UC_RdUg3ZoasAQ-cDJf72RrA", "search_query": "Anthony Mangun"}, # The Pentecostals of Alexandria
    {"channel_id": "UCmzsy-gfuq21gxbr1_iM1hA", "search_query": "Cortt Chavis"}, # Truth Chapel
    {"channel_id": "UCFhGlzS4FqKfURSd1bUoVBw", "search_query": "HL Sheppard"}, # The Church of Columbus
    {"channel_id": "UCKQzKNkkW_FDLLRaSdku8Tg", "search_query": "Jason Sciscoe"}, # The Church Triumphant Pasadena Texas
    {"channel_id": "UCJGBecbfmfvAhpDLLqX09Pw", "search_query": "The Mobilized Church Podcast"}, # The Dillingham Group
    {"channel_id": "UCChu9y6DhrhIRRmj3QsHouA", "search_query": "Shay Mann"}, # The Life Church - Dallas
    {"channel_id": "UCFaxz7a5itmg8pyvo4wpraw", "search_query": "Stan Gleason"}, # The Life Church KC
    {"channel_id": "UCuF42--wXfHqQvvacszGd-Q", "search_query": "Kevin Martin"}, # The Pentecostal Church of Atascocita
    {"channel_id": "UCd992JHTuo2bWcluvB53Msg", "search_query": "Jerry Dean"}, # The Pentecostals of Bossier City 
    {"channel_id": "UC_NQvCyBbMGWI4gUqtIF-UQ", "search_query": "Mark Hattabaugh"}, # The Pentecostals of Cooper City
    {"channel_id": "UCAEzWTGhdIvBx76w4hsuVpw", "search_query": "Jimmy Toney"}, # The Pentecostals of Gainesville
    {"channel_id": "UCSqnIW5tsu4P3Asi53kzbWw", "search_query": "Luke Levine"}, # The Sanctuary Quad Cities
    {"channel_id": "UCrkVHVpGkJJLaJOrbs_cr4g", "search_query": "Joel Urshan"}, # Tree of Life Church Cincinnati
    {"channel_id": "UCQjIquPX5IYbagg-zXT5-Fw", "search_query": "Mark Powell"}, # Winnsboro UPC
    {"channel_id": "UCXUKFM6sMn5v1AZX8cVfSvA", "search_query": "Jerron Carney"}, # Woodlawn Church
]

def main():
    for item in channel_queries:
        channel_id = item["channel_id"]
        initial_search = item["search_query"]
        process_channel(channel_id, initial_search)

if __name__ == "__main__":
    main()