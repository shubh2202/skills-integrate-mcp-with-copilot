"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path
from typing import Dict, Any
from pymongo import MongoClient, ReturnDocument

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# MongoDB setup
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "mhs")
_client = MongoClient(MONGO_URL)
db = _client[DB_NAME]
activities_col = db.get_collection("activities")

# Seed initial activities if collection empty
def _seed_activities():
    if activities_col.count_documents({}) == 0:
        seed = [
            {
                "name": "Chess Club",
                "description": "Learn strategies and compete in chess tournaments",
                "schedule": "Fridays, 3:30 PM - 5:00 PM",
                "max_participants": 12,
                "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
            },
            {
                "name": "Programming Class",
                "description": "Learn programming fundamentals and build software projects",
                "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
                "max_participants": 20,
                "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
            },
            {
                "name": "Gym Class",
                "description": "Physical education and sports activities",
                "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
                "max_participants": 30,
                "participants": ["john@mergington.edu", "olivia@mergington.edu"]
            },
            {
                "name": "Soccer Team",
                "description": "Join the school soccer team and compete in matches",
                "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
                "max_participants": 22,
                "participants": ["liam@mergington.edu", "noah@mergington.edu"]
            },
            {
                "name": "Basketball Team",
                "description": "Practice and play basketball with the school team",
                "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
                "max_participants": 15,
                "participants": ["ava@mergington.edu", "mia@mergington.edu"]
            },
            {
                "name": "Art Club",
                "description": "Explore your creativity through painting and drawing",
                "schedule": "Thursdays, 3:30 PM - 5:00 PM",
                "max_participants": 15,
                "participants": ["amelia@mergington.edu", "harper@mergington.edu"]
            },
            {
                "name": "Drama Club",
                "description": "Act, direct, and produce plays and performances",
                "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
                "max_participants": 20,
                "participants": ["ella@mergington.edu", "scarlett@mergington.edu"]
            },
            {
                "name": "Math Club",
                "description": "Solve challenging problems and participate in math competitions",
                "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
                "max_participants": 10,
                "participants": ["james@mergington.edu", "benjamin@mergington.edu"]
            },
            {
                "name": "Debate Team",
                "description": "Develop public speaking and argumentation skills",
                "schedule": "Fridays, 4:00 PM - 5:30 PM",
                "max_participants": 12,
                "participants": ["charlotte@mergington.edu", "henry@mergington.edu"]
            }
        ]
        activities_col.insert_many(seed)


@app.on_event("startup")
def startup_event():
    try:
        # Force a connection check
        _client.server_info()
    except Exception:
        # If MongoDB is not available at startup we'll still allow the app to run
        # but endpoints will raise errors when called.
        print("Warning: Could not connect to MongoDB at", MONGO_URL)
    else:
        _seed_activities()


def _activity_to_dict(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "description": doc.get("description"),
        "schedule": doc.get("schedule"),
        "max_participants": doc.get("max_participants"),
        "participants": doc.get("participants", []),
    }


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    docs = activities_col.find()
    result = {}
    for d in docs:
        name = d.get("name")
        if name:
            result[name] = _activity_to_dict(d)
    return result


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    # Find activity by name
    activity = activities_col.find_one({"name": activity_name})
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    participants = activity.get("participants", [])
    max_p = activity.get("max_participants")

    if email in participants:
        raise HTTPException(status_code=400, detail="Student is already signed up")

    if max_p is not None and len(participants) >= int(max_p):
        raise HTTPException(status_code=400, detail="Activity is full")

    updated = activities_col.find_one_and_update(
        {"name": activity_name},
        {"$addToSet": {"participants": email}},
        return_document=ReturnDocument.AFTER,
    )
    if not updated:
        raise HTTPException(status_code=500, detail="Unable to update activity")

    return {"message": f"Signed up {email} for {activity_name}", "activity": _activity_to_dict(updated)}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str):
    """Unregister a student from an activity"""
    activity = activities_col.find_one({"name": activity_name})
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    participants = activity.get("participants", [])
    if email not in participants:
        raise HTTPException(status_code=400, detail="Student is not signed up for this activity")

    updated = activities_col.find_one_and_update(
        {"name": activity_name},
        {"$pull": {"participants": email}},
        return_document=ReturnDocument.AFTER,
    )
    if not updated:
        raise HTTPException(status_code=500, detail="Unable to update activity")

    return {"message": f"Unregistered {email} from {activity_name}", "activity": _activity_to_dict(updated)}
