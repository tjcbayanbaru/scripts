import os
import sys
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import datetime
import pytz
import calendar

# Permissions for YouTube
SCOPES = ['https://www.googleapis.com/auth/youtube']
client_secrets_path = "C:\\Users\\tjcbb\\Documents\\script\\youtube_scheduler_key.json"
token_path = "token.pickle"

# Target Weekly Schedule (Malaysia Time)
WEEKLY_SCHEDULE = [
    {"weekday": 4, "hour": 19, "minute": 30, "label": "Night Service"},
    {"weekday": 5, "hour": 10, "minute": 30, "label": "Morning Service"},
    {"weekday": 5, "hour": 14, "minute": 30, "label": "Afternoon Service"}
]


def get_authenticated_service():
    creds = None
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    token_path = os.path.join(BASE_DIR, 'youtube_scheduler_token.pickle')

    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None

        if not creds:
            if not os.path.exists(client_secrets_path):
                print(f"❌ Error: Could not find {client_secrets_path}")
                return None

            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)

    return build('youtube', 'v3', credentials=creds)


def get_existing_broadcasts(youtube):
    """Fetch all scheduled broadcasts from YouTube safely."""
    broadcasts = []
    request = youtube.liveBroadcasts().list(
        part="snippet,contentDetails,status",
        broadcastStatus="upcoming",
        maxResults=50
    )
    response = request.execute()

    for item in response.get("items", []):
        scheduled_time = item.get("snippet", {}).get("scheduledStartTime") \
                         or item.get("contentDetails", {}).get("scheduledStartTime") \
                         or item.get("status", {}).get("scheduledStartTime")
        if scheduled_time:
            title = item["snippet"].get("title", "")
            broadcasts.append((scheduled_time, title))

    return broadcasts


def get_services_for_month(youtube, target_year, target_month):
    tz = pytz.timezone("Asia/Kuala_Lumpur")
    now = datetime.datetime.now(tz)
    last_day = calendar.monthrange(target_year, target_month)[1]

    existing = get_existing_broadcasts(youtube)
    existing_times = [datetime.datetime.fromisoformat(t.replace("Z", "+00:00")) for t, _ in existing]

    monthly_slots = []

    for day in range(1, last_day + 1):
        current_date = datetime.date(target_year, target_month, day)
        weekday = current_date.weekday()

        for template in WEEKLY_SCHEDULE:
            if weekday == template["weekday"]:
                naive_dt = datetime.datetime.combine(
                    current_date,
                    datetime.time(hour=template["hour"], minute=template["minute"])
                )
                service_time = tz.localize(naive_dt)

                if service_time > now:
                    # Skip if exact datetime already exists
                    already_scheduled = any(abs((et.astimezone(tz) - service_time).total_seconds()) < 60 for et in existing_times)
                    if not already_scheduled:
                        monthly_slots.append((service_time, template["label"]))
                    else:
                        print(f"⏭ Skipped: {service_time.strftime('%d %b %Y %I.%M %p')} already scheduled")

    monthly_slots.sort(key=lambda x: x[0])
    return monthly_slots


def schedule_stream(youtube, title, description, next_service):
    start_time = next_service.astimezone(datetime.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z')

    broadcast_request = youtube.liveBroadcasts().insert(
        part="snippet,status,contentDetails",
        body={
            "snippet": {
                "title": title,
                "description": description,
                "scheduledStartTime": start_time
            },
            "status": {
                "privacyStatus": "public",
                "selfDeclaredMadeForKids": False
            },
            "contentDetails": {
                "enableAutoStart": True,
                "enableAutoStop": True
            }
        }
    )
    broadcast_response = broadcast_request.execute()
    broadcast_id = broadcast_response['id']

    stream_request = youtube.liveStreams().insert(
        part="snippet,cdn",
        body={
            "snippet": {"title": f"Stream Key for: {title}"},
            "cdn": {
                "frameRate": "variable",
                "ingestionType": "rtmp",
                "resolution": "variable"
            }
        }
    )
    stream_response = stream_request.execute()
    stream_id = stream_response['id']
    stream_key = stream_response['cdn']['ingestionInfo']['streamName']

    youtube.liveBroadcasts().bind(
        id=broadcast_id,
        part="id,contentDetails",
        streamId=stream_id
    ).execute()

    print(f"  ✅ Scheduled: {title}")
    print(f"     Stream ID:  {broadcast_id}")
    print(f"     Stream Key: {stream_key}\n")

def privatize_all_non_private_past_broadcasts(youtube):
    """Paginate through all completed broadcasts and privatize non-private ones."""
    request = youtube.liveBroadcasts().list(
        part="id,snippet,status",
        broadcastStatus="completed",
        maxResults=50,
    )
    response = request.execute()

    for item in response.get("items", []):
        broadcast_id = item["id"]
        title = item["snippet"].get("title", "Untitled")
        current_privacy = item["status"].get("privacyStatus", "")

        if current_privacy in ("public"):
            youtube.liveBroadcasts().update(
                part="status",
                body={
                    "id": broadcast_id,
                    "status": {
                        "privacyStatus": "private"
                    }
                }
            ).execute()
            print(f"🔒 Privatized: {title} (ID: {broadcast_id})")


if __name__ == "__main__":
    tz = pytz.timezone("Asia/Kuala_Lumpur")
    now = datetime.datetime.now(tz)

    # Default to scheduling for current month
    target_year = now.year
    target_month = now.month

    service = get_authenticated_service()

    # Handle command-line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        # If user types "next", bump to next month
        if arg == "current":
            # Do nothing, it is already default to current month
            pass
        elif arg == "next":
            if target_month == 12:
                target_month = 1
                target_year += 1
            else:
                target_month += 1
        elif arg == "private":
            if service:
                print("\n🔄 Updating past broadcasts to private...")
                privatize_all_non_private_past_broadcasts(service)
            else:
                print("\nError 'service' object is null")
            sys.exit(0)  # Exit after privatizing

    if not service:
        print("\nError 'service' object is null")
        sys.exit(0)  # Exit after privatizing

    upcoming_services = get_services_for_month(service, target_year=target_year, target_month=target_month)

    print("\n" + "=" * 50)
    print(f"📦 MONTHLY SCHEDULER: Found {len(upcoming_services)} new service(s) for {calendar.month_name[target_month]} {target_year}...")
    print("=" * 50 + "\n")

    for service_time, label in upcoming_services:
        date_str = service_time.strftime("%d %b %Y (%A)")
        time_str = service_time.strftime("%I.%M %p")
        description_header = f"{label}, {time_str}"

        stream_desc = (
            f"{description_header}\n\n"
            f"Dear brethren, family and friends, we welcome you to the TJC Bayan Baru service live stream!\n\n"
            f"For copyright reasons, certain hymns will not be broadcasted. "
            f"So you may find the channel muted during those hymns."
        )

        stream_title = f"TJC Bayan Baru Live Stream - {date_str} {label}"

        schedule_stream(
            youtube=service,
            title=stream_title,
            description=stream_desc,
            next_service=service_time
        )

    print("=" * 50)
    print("🎉 All streams have been queued up successfully!")
    print("=" * 50)
