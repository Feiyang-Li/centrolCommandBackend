# a system of ranking Friend within the friend list.
from fastapi import Request, HTTPException
from psycopg2.extras import RealDictCursor
# rereviewing documment within Person collection. Assigning weight based on the rereview.
# the weight is defined based on the similarity in hobbit, skills, interest, postion, and distances relative to users.
#   It should also based on the usefullness of the connection. 

def recommendatedTable(num: int, request: Request):
    # provided number of recommendated Friends request and provide you with
    #   that much of information
    conn = None
    try:
        conn = request.app.state.connection_pool.getconn()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM friend ORDER BY RANDOM() LIMIT %s;", (num, ))
            return cur.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            request.app.state.connection_pool.putconn(conn)