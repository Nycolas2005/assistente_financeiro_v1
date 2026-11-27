import os

# Keep automated tests isolated from any developer environment file.
os.environ["PLUGGY_CLIENT_ID"] = ""
os.environ["PLUGGY_CLIENT_SECRET"] = ""
os.environ["PLUGGY_ITEM_IDS"] = ""
