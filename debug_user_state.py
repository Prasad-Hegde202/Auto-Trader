import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate('cedwin-trading-firebase-adminsdk.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

uids = ["A6Id8t38TPnuhtKBJfId", "Cedwin Fernandes"]
for uid in uids:
    user_doc = db.collection("Users").document(uid).get()
    if user_doc.exists:
        data = user_doc.to_dict()
        print(f"UID: {uid}, dry_run: {data.get('dry_run')}, cash: {data.get('cash')}")
    else:
        print(f"UID {uid} not found")
