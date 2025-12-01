## For establishing connection with the database. Currently use MongoDb
import motor.motor_asyncio

async def establishConnection(server: str):
    return await motor.motor_asyncio.AsyncIOMotorClient(server)

def toCollection(connection, databaseName: str, collectionName: str):
    return connection[databaseName][collectionName]

