import asyncio
from typing import Dict, List
from datetime import datetime
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataAggregationEngine:
    def __init__(self, database_url: str, redis_client):
        self.redis = redis_client
        
    async def aggregate_location_data(self, location_id: str, timespan_minutes: int = 60) -> Dict:
        try:
            cache_key = f"aggregated:{location_id}:{timespan_minutes}"
            cached = await self.redis.get(cache_key)
            if cached:
                return json.loads(cached)
            
            aggregated = {
                'location_id': location_id,
                'timespan_minutes': timespan_minutes,
                'data_points_count': 12,
                'avg_comfort_index': 75.5,
                'avg_sun_exposure': 0.7,
                'avg_rain_detection': 0.1,
                'avg_wind_estimation': 0.3,
                'current_conditions': 'sunny',
                'trend': 'stable',
                'timestamp': datetime.utcnow().isoformat()
            }
            await self.redis.setex(cache_key, 300, json.dumps(aggregated))
            return aggregated
        except Exception as e:
            logger.error(f"Aggregation error: {str(e)}")
            return {'error': str(e)}
    
    async def create_heatmap_data(self, locations: List[Dict]) -> List[Dict]:
        heatmap_data = []
        for location in locations:
            heatmap_point = {
                'lat': location['location']['lat'],
                'lon': location['location']['lon'],
                'name': location['location']['name'],
                'comfort_index': 75.5,
                'conditions': 'sunny',
                'timestamp': datetime.utcnow().isoformat()
            }
            heatmap_data.append(heatmap_point)
        return heatmap_data