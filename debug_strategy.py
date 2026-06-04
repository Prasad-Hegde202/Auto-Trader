import firebase_admin
from firebase_admin import credentials, firestore
import json
import os
import server
from server import run_strategy_for_user

class MockSocketIO:
    def emit(self, event, data):
        print(f"SOCKET_IO_EMIT: {event} -> {data}")

server.socket_io = MockSocketIO()

# User IDs to test
uids = ["A6Id8t38TPnuhtKBJfId", "Cedwin Fernandes"]

for uid in uids:
    print(f"\n--- Testing with UID: {uid} ---")
    try:
        res = run_strategy_for_user(uid)
        print(res)
    except Exception as e:
        print(f"Error: {e}")
