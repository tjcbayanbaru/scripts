import requests
from requests.exceptions import Timeout
import json
import tkinter as tk
from bs4 import BeautifulSoup
from tkinter import font
from enum import Enum

####################################################################
# Start of Logging feature
# Whatever you print, including "print()", will be redirected to log
####################################################################
import logging
import sys
import datetime
import os
import inspect
THIS_FILE_NAME = os.path.basename(inspect.getfile(inspect.currentframe())) # For printing this into the log

LOG_PATH = "C:/Users/tjcbb/Documents/script/log/"
LOG_NAME = f"{datetime.date.today().strftime('%Y-%m-%d')}.log" # Log filename is Today's date
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_PATH + LOG_NAME, mode='a')
    ]
)
class StreamToLogger:
    def __init__(self, logger, level):
        self.logger = logger
        self.level = level
        self.linebuf = ''

    def write(self, buf):
        for line in buf.rstrip().splitlines():
            self.logger.log(self.level, line.rstrip())

    def flush(self):
        pass  # No-op for compatibility

# Redirect all output to the logging file
sys.stdout = StreamToLogger(logging.getLogger('STDOUT'), logging.INFO)
sys.stderr = StreamToLogger(logging.getLogger('STDERR'), logging.ERROR)
# But disable certain log cos too annoying
logging.getLogger("requests").setLevel(logging.ERROR)
logging.getLogger("urllib3").setLevel(logging.ERROR)
########################
# End of Logging Feature
########################

class LogStatus(Enum):
    """
    To handle log printing, so that the logging is not overwhelmed with repetitive logs
    """
    NONE        = 1
    IS_LIVE     = 2
    NOT_LIVE_1  = 3 # I have a place that prints NOT_LIVE
    NOT_LIVE_2  = 4 # I have 2nd place that prints NOT_LIVE

##########################
# Global Variable, Configs
##########################
class GlobalVar:
    # Key, URL
    CONFIG_PATH = os.path.join(os.path.dirname(__file__), "live_check_script_key.json")
    _config = None
    with open(CONFIG_PATH, "r") as f:
        _config = json.load(f)

    API_KEY     = _config.get("API_KEY", "")
    CHANNEL_ID  = _config.get("CHANNEL_ID", "")
    CHANNEL_URL = f"https://www.youtube.com/channel/{CHANNEL_ID}/live"

    # Settings, Configs.. etc
    COUNTDOWN_TIMER         = 60
    UI_WIDTH_SIZE_LIVE      = 230
    UI_HEIGHT_SIZE_LIVE     = 120
    UI_WIDTH_SIZE_OFFLINE   = 350
    UI_HEIGHT_SIZE_OFFLINE  = 240
    SPACING                 = 300
    FONT_SIZE_LIVE          = 10
    FONT_SIZE_OFFLINE       = 17
    UI_WIDTH                = UI_WIDTH_SIZE_OFFLINE
    UI_HEIGHT               = UI_HEIGHT_SIZE_OFFLINE
    UPDATE_LIVE_STRING_FLAG     = False
    LIVESTREAM_LOGGING_STATUS   = LogStatus.NONE

    # TEMPORARY PATCH - 1 Nov 2025
    TEMP_PRINT_HREF_LINK_ONE = False

    # Create the UI window
    root = tk.Tk()

    # Get your current window screen width & height
    SCREEN_WIDTH    = root.winfo_screenwidth()
    SCREEN_HEIGHT   = root.winfo_screenheight()

    # Set your UI Position, this one set to Top Right
    X_POSITION = SCREEN_WIDTH - UI_WIDTH - SPACING
    Y_POSITION = SPACING

    # Now apply your UI attributes
    root.title("YouTube Live Status")
    root.geometry(f"{UI_WIDTH}x{UI_HEIGHT}+{X_POSITION}+{Y_POSITION}")

    # Keeps the window always on top, no one can cover it
    root.attributes("-topmost", True)

    ### Remove title bar (No minimize, maximize, close buttons) ###
    # root.overrideredirect(True)

    ### Press Escape button to close ###
    # root.bind("<Escape>", lambda e: root.destroy())

    # Create a frame to put text
    frame = tk.Frame(root)
    frame.pack(expand=True)

    # Let's put font size 9 as default
    label_countdown = tk.Label(frame, text="", font=("Arial", 9), fg="black")
    label_countdown.pack()

    label_concurrent_viewer = tk.Label(frame, text="Concurrent Viewer: -", font=("Arial", 9), fg="black")
    label_concurrent_viewer.pack()

    label_peak_viewer = tk.Label(frame, text="Peak Viewer: -", font=("Arial", 9), fg="black")
    label_peak_viewer.pack()

    label_live = tk.Label(frame, text="Checking live status...", font=("Arial", 9, "bold"), fg="black")
    label_live.pack()

    peak_viewer = 0

#########################################
# Update background color for all objects
#########################################
def update_background_color(color):
    GlobalVar.root.configure(bg=str(color))             # Update root background
    GlobalVar.frame.config(bg=GlobalVar.root["bg"])     # Update frame background

    # Update background for all labels inside the frame
    for widget in GlobalVar.frame.winfo_children():
        if isinstance(widget, tk.Label): # Apply only to labels
            widget.config(bg=GlobalVar.root["bg"]) # Update their background

###########################################
# Update the global variable
###########################################
def update_UI_size(WIDTH_SIZE, HEIGHT_SIZE):
    GlobalVar.UI_WIDTH   = WIDTH_SIZE
    GlobalVar.UI_HEIGHT  = HEIGHT_SIZE
    GlobalVar.X_POSITION = GlobalVar.SCREEN_WIDTH - GlobalVar.UI_WIDTH - GlobalVar.SPACING
    GlobalVar.Y_POSITION = GlobalVar.SPACING
    GlobalVar.root.geometry(f"{GlobalVar.UI_WIDTH}x{GlobalVar.UI_HEIGHT}+{GlobalVar.X_POSITION}+{GlobalVar.Y_POSITION}")

###########################################
# Function to update font size
###########################################
def update_font_size(new_size):
    labels = [GlobalVar.label_countdown,
              GlobalVar.label_concurrent_viewer,
              GlobalVar.label_peak_viewer,
              GlobalVar.label_live]
    for widget in labels:
        current_font = font.Font(font=widget["font"])
        current_font.configure(size=new_size)
        widget.configure(font=current_font)

##############################
# Function to handle countdown!
##############################
def start_countdown(seconds):
    if seconds >= 0:
        GlobalVar.label_countdown.config(text=f"Next update in: {seconds} sec", fg="black")
        GlobalVar.root.after(1000, start_countdown, seconds - 1) # Update every second
    else:
        update_viewers()
    return

###########################################
# Function to handle if youtube is not live
###########################################
def handle_not_live(my_text="YOUTUBE NOT LIVE", my_timer=GlobalVar.COUNTDOWN_TIMER):
    GlobalVar.label_live.config(text=my_text, fg="red")
    update_background_color("yellow")
    update_font_size(GlobalVar.FONT_SIZE_OFFLINE)
    # This sequence cannot be changed. It will disturb the code logic
    GlobalVar.root.deiconify() # Restore the window if it's minimized
    GlobalVar.root.lift()      # Bring it to the top
    update_UI_size(GlobalVar.UI_WIDTH_SIZE_OFFLINE, GlobalVar.UI_HEIGHT_SIZE_OFFLINE)
    start_countdown(my_timer)
    GlobalVar.UPDATE_LIVE_STRING_FLAG = False

#############################################################
# The function that runs the UI, can say is the MAIN FUNCTION
#############################################################
def update_viewers():
    VIDEO_ID = None

    # TEMPORARY PATCH - 1 Nov 2025
    link = None
    href = ""
    soup = None

    try:
        response = requests.get(GlobalVar.CHANNEL_URL, timeout=10) # Check youtube live URL
        if response.status_code != 200:
            logging.error(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: {response.status_code}")
            handle_not_live("STATUS CODE != 200")
            return

        try:
            html = response.text
            if not html or not isinstance(html, str):
                raise ValueError("Response text is empty or not a string.")
            soup = BeautifulSoup(html, "html.parser")
        except Exception as e:
            logging.error(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: {e}")
            handle_not_live("UNKNOWN ERROR,\nCHECK LOG")
            return

        for link in soup.find_all("link", {"rel": "canonical"}):
            href = link.get("href", "")
            if "watch?v=" in href:
                VIDEO_ID = link["href"].split("watch?v=")[-1]
                break

    except Exception as e:
        logging.error(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: {e}")
        # Sometimes, it's just random readtimeout or other random error that is not related to Wifi down
        # Hence, put a timer countdown to 10 seconds so that it can quickly update back to online if it is not wifi down problem
        handle_not_live("WIFI PROBABLY DOWN", 10)
        return

    if VIDEO_ID is None:
        if GlobalVar.LIVESTREAM_LOGGING_STATUS is not LogStatus.NOT_LIVE_1:
            GlobalVar.LIVESTREAM_LOGGING_STATUS = LogStatus.NOT_LIVE_1
            logging.info(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: handle_not_live()")
            # TEMPORARY PATCH - 1 Nov 2025
            logging.info(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: link = {link}")
            logging.info(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: href = {href}")
        handle_not_live()
        return

    URL = f"https://www.googleapis.com/youtube/v3/videos?part=liveStreamingDetails&id={VIDEO_ID}&key={GlobalVar.API_KEY}"
    response = requests.get(URL) # Send query to youtube
    if response.status_code != 200:
        logging.error(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: HTTP status code: {response.status_code}")

    try:
        data = response.json()
    except ValueError as e:
        logging.error(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: {e}")

    live_details = None
    try:
        items = data.get("items")
        if not items or not isinstance(items, list):
            raise ValueError("Missing or invalid 'items' list in response.")

        first_item = items[0]
        if not isinstance(first_item, dict):
            raise TypeError("First item is not a dictionary.")

        live_details = first_item.get("liveStreamingDetails", None)
        if live_details is None:
            logging.error(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: Warning: 'liveStreamingDetails' not found.")

    except (ValueError, TypeError, IndexError) as e:
        logging.error(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: {e}")

    actual_start_time = None
    if live_details is not None:
        actual_start_time = live_details.get("actualStartTime", None)

    if actual_start_time is None:
        if GlobalVar.LIVESTREAM_LOGGING_STATUS is not LogStatus.NOT_LIVE_2:
            GlobalVar.LIVESTREAM_LOGGING_STATUS = LogStatus.NOT_LIVE_2
            logging.info(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: handle_not_live()")
        handle_not_live()
        return

    # For debugging purposes
    # print(json.dumps(data, indent=4))

    # Reaching here means LIVE!
    if GlobalVar.LIVESTREAM_LOGGING_STATUS is not LogStatus.IS_LIVE:
        GlobalVar.LIVESTREAM_LOGGING_STATUS = LogStatus.IS_LIVE
        logging.info(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: Live!")

    # TEMPORARY PATCH - 1 Nov 2025
    if GlobalVar.TEMP_PRINT_HREF_LINK_ONE is False:
        GlobalVar.TEMP_PRINT_HREF_LINK_ONE = True
        logging.info(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: link = {link}")
        logging.info(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno}: href = {href}")

    # Display live, display number of viewers
    if GlobalVar.UPDATE_LIVE_STRING_FLAG == False:
        GlobalVar.label_live.config(text="CHANNEL IS LIVE", fg="green")
        update_background_color("white")
        update_UI_size(GlobalVar.UI_WIDTH_SIZE_LIVE, GlobalVar.UI_HEIGHT_SIZE_LIVE)
        update_font_size(GlobalVar.FONT_SIZE_LIVE)
        GlobalVar.UPDATE_LIVE_STRING_FLAG = True

    concurrent_viewers = int(live_details.get("concurrentViewers", 0))
    GlobalVar.peak_viewer = max(concurrent_viewers, GlobalVar.peak_viewer)
    GlobalVar.label_concurrent_viewer.config(text=f"Concurrent Viewer: {concurrent_viewers}")
    GlobalVar.label_peak_viewer.config(text=f"Peak Viewer: {GlobalVar.peak_viewer}")

    start_countdown(GlobalVar.COUNTDOWN_TIMER)
    return

###############
# Run the Code!
###############
logging.info(f"{THIS_FILE_NAME}:{inspect.currentframe().f_lineno} Program start!")
update_viewers()
GlobalVar.root.mainloop()
