import firebase_admin
from firebase_admin import credentials, firestore
import json
import os

try:
    cred = credentials.Certificate('cedwin-trading-firebase-adminsdk.json')
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    
    users = db.collection('Users').stream()
    for user in users:
        data = user.to_dict()
        print(f"User ID: {user.id}, Cash: {data.get('cash')}, Dry Run: {data.get('dry_run')}")
except Exception as e:
    print(f"Error: {e}")
