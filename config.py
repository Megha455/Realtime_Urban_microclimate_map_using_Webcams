import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = 0
    
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", 5432))
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "microclimate")
    
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    WEBCAM_URLS: List[dict] = [
        {"id": "cam_001", "url": "https://images.earthcam.com/ec_metros/ourcams/fridays.jpg", 
         "location": {"lat": 40.7589, "lon": -73.9851, "name": "Times Square NYC"}},
        {"id": "cam_002", "url": "https://www.earthcam.com/usa/newyork/statueofliberty/images/current.jpg",
         "location": {"lat": 40.6892, "lon": -74.0445, "name": "Statue of Liberty"}}
    ]
    
    SUN_THRESHOLD: float = 0.6
    RAIN_THRESHOLD: float = 0.5
    FOLIAGE_THRESHOLD: float = 0.4
    WEBCAM_FETCH_INTERVAL: int = 300
    CV_PROCESS_INTERVAL: int = 60
    
    @property
    def database_url(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    class Config:
        env_file = ".env"

settings = Settings()