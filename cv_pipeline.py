import cv2
import numpy as np
from typing import Dict
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CVPipeline:
    def __init__(self, sun_threshold=0.6, rain_threshold=0.5, foliage_threshold=0.4):
        self.sun_threshold = sun_threshold
        self.rain_threshold = rain_threshold
        self.foliage_threshold = foliage_threshold
        
    def analyze_image(self, img_array: np.ndarray) -> Dict:
        try:
            hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            
            sun_score = self._detect_sun_shadow(img_array, hsv)
            rain_score = self._detect_rain(img_array, gray)
            wind_score = self._estimate_wind(img_array, gray)
            foliage_score = self._detect_foliage(hsv)
            surface_wetness = self._detect_surface_wetness(hsv, gray)
            comfort_index = self._calculate_comfort_index(sun_score, rain_score, wind_score, surface_wetness)
            
            result = {
                'timestamp': datetime.utcnow().isoformat(),
                'sun_exposure': sun_score,
                'rain_detection': rain_score,
                'wind_estimation': wind_score,
                'foliage_coverage': foliage_score,
                'surface_wetness': surface_wetness,
                'comfort_index': comfort_index,
                'conditions': self._classify_conditions(sun_score, rain_score, wind_score)
            }
            return result
        except Exception as e:
            logger.error(f"CV analysis error: {str(e)}")
            return {'error': str(e)}
    
    def _detect_sun_shadow(self, img: np.ndarray, hsv: np.ndarray) -> float:
        v_channel = hsv[:, :, 2]
        avg_brightness = np.mean(v_channel) / 255.0
        contrast = np.std(v_channel) / 255.0
        sun_score = (avg_brightness * 0.7 + contrast * 0.3)
        return float(sun_score)
    
    def _detect_rain(self, img: np.ndarray, gray: np.ndarray) -> float:
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        vertical_edges = np.abs(sobely)
        horizontal_edges = np.abs(sobelx)
        if np.sum(horizontal_edges) > 0:
            streak_ratio = np.sum(vertical_edges) / np.sum(horizontal_edges)
        else:
            streak_ratio = 1.0
        rain_score = min(1.0, (streak_ratio - 0.8) / 0.5) if streak_ratio > 0.8 else 0.0
        return float(rain_score)
    
    def _estimate_wind(self, img: np.ndarray, gray: np.ndarray) -> float:
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        sharpness = laplacian.var()
        wind_score = max(0, 1.0 - (sharpness / 1000.0))
        return float(wind_score)
    
    def _detect_foliage(self, hsv: np.ndarray) -> float:
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])
        mask = cv2.inRange(hsv, lower_green, upper_green)
        foliage_score = np.sum(mask > 0) / mask.size
        return float(foliage_score)
    
    def _detect_surface_wetness(self, hsv: np.ndarray, gray: np.ndarray) -> float:
        v_channel = hsv[:, :, 2]
        bright_mask = v_channel > 200
        bright_ratio = np.sum(bright_mask) / bright_mask.size
        s_channel = hsv[:, :, 1]
        low_sat_mask = s_channel < 50
        low_sat_ratio = np.sum(low_sat_mask) / low_sat_mask.size
        wetness_score = (bright_ratio * 0.6 + low_sat_ratio * 0.4)
        return float(wetness_score)
    
    def _calculate_comfort_index(self, sun: float, rain: float, wind: float, wetness: float) -> float:
        ideal_sun = 0.6
        sun_comfort = 1.0 - abs(sun - ideal_sun)
        rain_comfort = 1.0 - rain
        wind_comfort = 1.0 - wind
        wetness_comfort = 1.0 - wetness
        comfort = (sun_comfort * 0.3 + rain_comfort * 0.35 + wind_comfort * 0.15 + wetness_comfort * 0.2)
        return float(comfort * 100)
    
    def _classify_conditions(self, sun: float, rain: float, wind: float) -> str:
        if rain > self.rain_threshold:
            return "rainy"
        elif sun > self.sun_threshold and wind < 0.3:
            return "sunny"
        elif sun < 0.3:
            return "cloudy"
        elif wind > 0.6:
            return "windy"
        else:
            return "partly_cloudy"