from fastapi import APIRouter, Depends, HTTPException, Path, Query, Body, Request
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Annotated
from psycopg2.extras import RealDictCursor
import json
from .ranking import recommendatedTable


def to_pg_array(pylist):
    """Convert a Python list to a PostgreSQL array string."""
    if pylist is None:
        return None
    return "{" + ",".join(map(str, pylist)) + "}"

class Friend(BaseModel):
    # general
    alas: str | None = None
    active: bool = True
    # contact information
    salutation: str | None = None
    name: str  # require
    phone: str | None = None
    email: EmailStr | None = None
    contact_other: dict | None = None

    # address information
    country: str | None = None
    province: str | None = None
    city: str | None = None
    address: str | None = None
    postal_code: str | None = None
    address_other: dict | None = None

    # Descriptive infromation
    position: str | None = None
    company: str | None = None
    hobbits: dict | None = None
    skills: dict | None = None
    interests: dict | None = None
    description_other: dict | None = None
    relationship: dict | None = None # the dictionary would represent the relationship

    # last activities and discovery
    date: datetime | None = None
    location: str | None = None
    active_describe: str | None = None
    status: str | None = None
    quality: int = 0
    friendlyness: int | None = Field(default=None, ge=0, le=10)  # 0-10 scale
    terminated: bool = False 
    accomplishment: dict | None = None 
class FriendPatch(BaseModel):
    # general
    alas: str | None = None
    active: bool | None = None
    # contact information
    salutation: str | None = None
    name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    contact_other: dict | None = None

    # address information
    country: str | None = None
    province: str | None = None
    city: str | None = None
    address: str | None = None
    postal_code: str | None = None
    address_other: dict | None = None

    # Descriptive infromation
    position: str | None = None
    company: str | None = None
    hobbits: dict | None = None
    skills: dict | None = None
    interests: dict | None = None
    description_other: dict | None = None
    relationship: dict | None = None  # the dictionary would represent the relationship

    # last activities and discovery
    date: datetime | None = Field(default=None)
    location: str | None = Field(default=None)
    active_describe: str | None = Field(default=None)
    status: str | None = Field(default=None)
    quality: int | None = Field(default=None, ge=0, le=10)  # 0-10 scale
    terminated: bool | None = Field(default=None)
    accomplishment: dict | None = None

class InputFriend(Friend):
    name: str | None = None
router = APIRouter(
    prefix="/app/friends",
    tags=["friends"]
)


def convert_objectid(document):
    if "_id" in document:
        document["_id"] = str(document["_id"])
    return document

@router.get("/")
def get_welcome():
    return {"response": "Welcome to be inside customer section"}

@router.get("/get/all")
async def getAllFriends(request: Request):
    ## get all friends list (expensive)
    conn = None
    try:
        conn = request.app.state.connection_pool.getconn()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM friend;")
            return cur.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            request.app.state.connection_pool.putconn(conn)  # Return the connection to the pool

@router.get("/get/sets")
async def get_friendSets(
    request: Request,
    limit: int = Query(default=20, ge=1),
    offset: int = Query(default=0, ge=0)
):
    conn = None
    try:
        conn = request.app.state.connection_pool.getconn()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM friend ORDER BY identify_id LIMIT %s OFFSET %s;", (limit, offset))
            return cur.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            request.app.state.connection_pool.putconn(conn)

@router.get("/get/{identify_id}")
async def get_friend(identify_id: int, request: Request):
    conn = None
    try:
        conn = request.app.state.connection_pool.getconn()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM friend WHERE identify_id = %s;", (identify_id, ))
            customer = cur.fetchone() # there should be only one more wouldn't since identify_id is the prim key
            if customer:
                return customer
            else:
                raise HTTPException(status_code=404, detail="Customer not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            request.app.state.connection_pool.putconn(conn)


@router.post("/post/create")
async def create_friend(friend: Friend, request: Request):
    conn = None
    try:
        pool = request.app.state.connection_pool
        conn = pool.getconn()

        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                INSERT INTO friend (
                    alas, active,
                    salutation, name, phone, email, contact_other,
                    country, province, city, address, postal_code, address_other,
                    position, company, hobbits, skills, interests, description_other, relationship,
                    date, location, active_describe, status, quality
                ) VALUES (
                    %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                ) RETURNING *;
            """, (
                friend.alas,
                friend.active,
                friend.salutation,
                friend.name,
                friend.phone,
                friend.email,
                json.dumps(friend.contact_other) if friend.contact_other else None,
                friend.country,
                friend.province,
                friend.city,
                friend.address,
                friend.postal_code,
                json.dumps(friend.address_other) if friend.address_other else None,
                friend.position,
                friend.company,
                json.dumps(friend.hobbits) if friend.hobbits else None,
                json.dumps(friend.skills) if friend.skills else None,
                json.dumps(friend.interests) if friend.interests else None,
                json.dumps(friend.description_other) if friend.description_other else None,
                json.dumps(friend.relationship) if friend.relationship else None,
                friend.date,
                friend.location,
                friend.active_describe,
                friend.status,
                friend.quality
            ))
            result = cur.fetchone()
            conn.commit()
            return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            pool.putconn(conn)


@router.patch("/friend/{fid}")
async def patch_friend(fid: int, update: FriendPatch, request: Request):
    conn = None
    try:
        pool = request.app.state.connection_pool
        conn = pool.getconn()

        update_data = update.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")

        # Convert dict/list fields to JSON strings if needed
        for key in update_data:
            if isinstance(update_data[key], (dict, list)):
                update_data[key] = json.dumps(update_data[key])

        set_clause = ", ".join([f"{field} = %s" for field in update_data])
        values = list(update_data.values())

        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT identify_id FROM friend WHERE identify_id = %s;", (fid,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Friend not found")

            cur.execute(
                f"UPDATE friend SET {set_clause} WHERE identify_id = %s RETURNING *;",
                values + [fid]
            )
            updated = cur.fetchone()
            conn.commit()
            return updated

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if conn:
            pool.putconn(conn)

@router.delete("/friend/{fid}")
async def delete_friend(fid: int, request: Request):
    conn = None
    try:
        pool = request.app.state.connection_pool
        conn = pool.getconn()

        with conn.cursor() as cur:
            cur.execute("SELECT identify_id FROM friend WHERE identify_id = %s;", (fid,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Friend not found")

            cur.execute("DELETE FROM friend WHERE identify_id = %s;", (fid,))
            conn.commit()
            return {"status": "success", "message": f"Friend with identify_id={fid} deleted"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if conn:
            pool.putconn(conn)


@router.get("/recommendation/{num}")
async def getRecommendationFriends(num: int, request: Request):
    # give you num of recommendation list of friends based on some ranking method
    return recommendatedTable(num, request)