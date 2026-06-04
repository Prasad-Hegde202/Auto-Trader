import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate('cedwin-trading-firebase-adminsdk.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

# Check positions for all users
users = list(db.collection('Users').stream())
for u in users:
    pos_ref = db.collection("Users").document(u.id).collection("Positions").get()
    trades_ref = db.collection("Users").document(u.id).collection("Pending_Trades").get()
    if len(pos_ref) > 0 or len(trades_ref) > 0:
        print(f"User {u.id}: {len(pos_ref)} positions, {len(trades_ref)} pending trades")
