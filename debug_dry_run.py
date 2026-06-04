import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate('cedwin-trading-firebase-adminsdk.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

uids = ["A6Id8t38TPnuhtKBJfId", "Cedwin Fernandes", "103776615126042932047", "Dave Fernandes", "Prasad Hegde", "temp_user"]

# Since the app runs in the same environment, maybe there's a file or something, but we can't inspect RAM of the running Flask app easily.
# But we can test what `is_dry_run` is exactly.
for uid in uids:
    user_doc = db.collection("Users").document(uid).get()
    user_data = user_doc.to_dict() if (user_doc.exists and user_doc.to_dict()) else {}
    is_dry_run = user_data.get("dry_run", True)
    print(f"{uid} -> is_dry_run: {is_dry_run}")

