from supabase import create_client, Client
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

# --- DATABASE Settings ---
load_dotenv('.env')
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')


def push_to_database(latitude, longitude, speed, imageUrl):
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    created_at = datetime.now(timezone.utc).isoformat()
    supabase.table("near-miss-log").insert(
        {
            "latitude": latitude,
            "longitude": longitude,
            "speed": speed,
            "imageUrl": imageUrl,
            "created_at": created_at
        }
    ).execute()
