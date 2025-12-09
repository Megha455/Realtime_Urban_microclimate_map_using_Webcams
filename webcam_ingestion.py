import asyncio
import aiohttp
from typing import List, Dict, Optional
from datetime import datetime
import logging
from io import BytesIO
from PIL import Image
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebcamIngestionService:
    def __init__(self, webcam_urls: List[Dict], redis_client):
        self.webcam_urls = webcam_urls
        self.redis = redis_client
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def start(self):
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30))
        logger.info("Webcam ingestion service started")
        
    async def stop(self):
        if self.session:
            await self.session.close()
        logger.info("Webcam ingestion service stopped")
        
    async def fetch_image(self, webcam: Dict) -> Optional[Dict]:
        try:
            async with self.session.get(webcam['url']) as response:
                if response.status == 200:
                    image_data = await response.read()
                    img = Image.open(BytesIO(image_data))
                    img_array = np.array(img)
                    
                    result = {
                        'id': webcam['id'],
                        'location': webcam['location'],
                        'image_data': image_data,
                        'image_array': img_array,
                        'timestamp': datetime.utcnow().isoformat(),
                        'status': 'success'
                    }
                    logger.info(f"Fetched image from {webcam['id']}")
                    return result
                else:
                    logger.warning(f"Failed to fetch {webcam['id']}: HTTP {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error fetching {webcam['id']}: {str(e)}")
            return None
            
    async def fetch_all_images(self) -> List[Dict]:
        tasks = [self.fetch_image(webcam) for webcam in self.webcam_urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        valid_results = [r for r in results if r and isinstance(r, dict)]
        logger.info(f"Fetched {len(valid_results)}/{len(self.webcam_urls)} images")
        return valid_results
        
    async def store_in_redis(self, image_data: Dict):
        key = f"webcam:{image_data['id']}:latest"
        metadata = {
            'id': image_data['id'],
            'location': str(image_data['location']),
            'timestamp': image_data['timestamp'],
            'status': image_data['status']
        }
        await self.redis.hset(key, mapping=metadata)
        await self.redis.expire(key, 600)