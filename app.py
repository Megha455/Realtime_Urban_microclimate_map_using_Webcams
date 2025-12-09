from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict
import asyncio
import redis.asyncio as redis
import logging
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings
from services.webcam_ingestion import WebcamIngestionService
from services.cv_pipeline import CVPipeline
from services.data_aggregation import DataAggregationEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Urban Micro-Climate API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

redis_client = None
webcam_service = None
cv_pipeline = None
data_engine = None
websocket_connections = []

@app.on_event("startup")
async def startup_event():
    global redis_client, webcam_service, cv_pipeline, data_engine
    redis_client = await redis.from_url(
        f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
        encoding="utf-8", decode_responses=True
    )
    webcam_service = WebcamIngestionService(settings.WEBCAM_URLS, redis_client)
    cv_pipeline = CVPipeline()
    data_engine = DataAggregationEngine(settings.database_url, redis_client)
    asyncio.create_task(background_tasks())
    logger.info("API started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    if redis_client:
        await redis_client.close()

async def background_tasks():
    while True:
        try:
            if websocket_connections:
                heatmap = await data_engine.create_heatmap_data(settings.WEBCAM_URLS)
                for ws in websocket_connections[:]:
                    try:
                        await ws.send_json({'type': 'update', 'data': heatmap, 'timestamp': datetime.utcnow().isoformat()})
                    except:
                        websocket_connections.remove(ws)
            await asyncio.sleep(30)
        except Exception as e:
            logger.error(f"Background task error: {str(e)}")
            await asyncio.sleep(10)

@app.get("/")
async def root():
    return {"status": "online", "service": "Urban Micro-Climate API", "version": "1.0.0"}

@app.get("/api/locations")
async def get_locations() -> List[Dict]:
    return [{'id': cam['id'], 'location': cam['location']} for cam in settings.WEBCAM_URLS]

@app.get("/api/location/{location_id}")
async def get_location_data(location_id: str, timespan: int = 60) -> Dict:
    return await data_engine.aggregate_location_data(location_id, timespan)

@app.get("/api/heatmap")
async def get_heatmap() -> List[Dict]:
    return await data_engine.create_heatmap_data(settings.WEBCAM_URLS)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    websocket_connections.append(websocket)
    try:
        heatmap = await data_engine.create_heatmap_data(settings.WEBCAM_URLS)
        await websocket.send_json({'type': 'initial', 'data': heatmap, 'timestamp': datetime.utcnow().isoformat()})
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_connections.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        if websocket in websocket_connections:
            websocket_connections.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.API_HOST, port=settings.API_PORT)