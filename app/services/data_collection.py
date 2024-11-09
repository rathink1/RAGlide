# app/services/data_collection.py

import requests
from bs4 import BeautifulSoup
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
import logging
from geopy.geocoders import Nominatim
from app.models.schemas import ParaglidingSite
import xml.etree.ElementTree as ET
from app.database.chromadb import ChromaDBManager
from app.services.embedding_service import EmbeddingService
import nltk
from tqdm import tqdm
import json
import os

class ParaglidingSiteCollector:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.geolocator = Nominatim(user_agent="paragliding_app")
        self.db = ChromaDBManager()
        self.embedding_service = EmbeddingService()
        
        # Ensure NLTK data is downloaded
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')

    async def collect_from_paraglidingearth(self) -> List[ParaglidingSite]:
        """Collect site data from paraglidingearth.com"""
        sites = []
        try:
            url = "https://www.paraglidingearth.com/pgearth/download.php?site=all&format=kml"
            async with requests.get(url) as response:
                root = ET.fromstring(await response.text())
                
                for placemark in root.findall(".//{http://www.opengis.net/kml/2.2}Placemark"):
                    try:
                        name = placemark.find(".//{http://www.opengis.net/kml/2.2}name").text
                        coords = placemark.find(".//{http://www.opengis.net/kml/2.2}coordinates").text
                        description = placemark.find(".//{http://www.opengis.net/kml/2.2}description").text
                        
                        lon, lat, elevation = map(float, coords.split(','))
                        
                        # Parse additional details from description
                        details = self._parse_paraglidingearth_description(description)
                        
                        site = ParaglidingSite(
                            site_name=name,
                            location={"lat": lat, "lon": lon},
                            elevation=elevation,
                            **details
                        )
                        sites.append(site)
                        
                    except Exception as e:
                        self.logger.error(f"Error parsing site {name}: {str(e)}")
                        continue
                        
            return sites
        except Exception as e:
            self.logger.error(f"Error collecting from ParaglidingEarth: {str(e)}")
            return []

    def collect_from_local_csv(self, filepath: str) -> List[ParaglidingSite]:
        """Import site data from local CSV file"""
        sites = []
        try:
            df = pd.read_csv(filepath)
            for _, row in df.iterrows():
                try:
                    site = ParaglidingSite(
                        site_name=row['site_name'],
                        location={
                            "lat": float(row['latitude']),
                            "lon": float(row['longitude'])
                        },
                        elevation=float(row['elevation']),
                        wind_direction=row['wind_direction'].split(','),
                        difficulty_level=row['difficulty_level'],
                        launch_type=row['launch_type'],
                        best_seasons=row['best_seasons'].split(','),
                        content=row['content'],
                        tags=row.get('tags', '').split(',') if pd.notna(row.get('tags')) else []
                    )
                    sites.append(site)
                except Exception as e:
                    self.logger.error(f"Error parsing CSV row: {str(e)}")
                    continue
                    
            return sites
        except Exception as e:
            self.logger.error(f"Error reading CSV file: {str(e)}")
            return []

    def process_site(self, site: ParaglidingSite) -> int:
        """Process a single site and store in database"""
        try:
            # Split content into sentences
            sentences = nltk.sent_tokenize(site.content)
            
            # Generate unique IDs
            base_id = f"{site.site_name.lower().replace(' ', '_')}_{datetime.now().isoformat()}"
            id_list = [f"{base_id}_{i}" for i in range(len(sentences))]
            
            # Prepare metadata
            metadata = {
                "site_name": site.site_name,
                "latitude": site.location.lat,
                "longitude": site.location.lon,
                "elevation": site.elevation,
                "wind_direction": ",".join(site.wind_direction),
                "difficulty_level": site.difficulty_level,
                "launch_type": site.launch_type,
                "best_seasons": ",".join(site.best_seasons),
                "tags": ",".join(site.tags) if site.tags else ""
            }
            
            metadata_list = [metadata.copy() for _ in sentences]
            
            # Generate embeddings
            embeddings = self.embedding_service.generate_embeddings(sentences)
            
            # Store in database
            self.db.add_documents(
                documents=sentences,
                embeddings=embeddings,
                metadatas=metadata_list,
                ids=id_list
            )
            
            return len(sentences)
            
        except Exception as e:
            self.logger.error(f"Error processing site {site.site_name}: {str(e)}")
            raise

    def export_template_csv(self, filepath: str = "site_template.csv"):
        """Export a template CSV file for manual site data entry"""
        template_data = {
            'site_name': ['Example Site'],
            'latitude': [45.5],
            'longitude': [-122.5],
            'elevation': [1000],
            'wind_direction': ['N,NW,NE'],
            'difficulty_level': ['Intermediate'],
            'launch_type': ['Ridge'],
            'best_seasons': ['Spring,Summer'],
            'content': ['Detailed site description...'],
            'tags': ['thermal,ridge,accessible']
        }
        
        df = pd.DataFrame(template_data)
        df.to_csv(filepath, index=False)
        print(f"Template CSV exported to {filepath}")

    def _parse_paraglidingearth_description(self, description: str) -> Dict:
        """Parse ParaglidingEarth description HTML"""
        try:
            soup = BeautifulSoup(description, 'html.parser')
            
            # Extract details
            wind_direction = soup.find('div', class_='wind') or []
            difficulty = soup.find('div', class_='difficulty') or "Unknown"
            launch_type = soup.find('div', class_='launch') or "Unknown"
            seasons = soup.find('div', class_='seasons') or []
            description_text = soup.find('div', class_='description') or ""
            
            return {
                "wind_direction": [w.strip() for w in wind_direction.text.split(',')] if wind_direction else [],
                "difficulty_level": difficulty.text.strip() if difficulty != "Unknown" else "Unknown",
                "launch_type": launch_type.text.strip() if launch_type != "Unknown" else "Unknown",
                "best_seasons": [s.strip() for s in seasons.text.split(',')] if seasons else [],
                "content": description_text.text.strip() if description_text else ""
            }
        except Exception as e:
            self.logger.error(f"Error parsing PE description: {str(e)}")
            return {
                "wind_direction": [],
                "difficulty_level": "Unknown",
                "launch_type": "Unknown",
                "best_seasons": [],
                "content": ""
            }

    async def add_site_from_coordinates(self, lat: float, lon: float, name: str = None) -> Optional[ParaglidingSite]:
        """Create a site entry from coordinates with elevation data"""
        try:
            # Get elevation data (you'll need to implement or use an elevation API)
            elevation = await self._get_elevation(lat, lon)
            
            # Get location details from reverse geocoding
            location = self.geolocator.reverse((lat, lon))
            
            site_name = name or f"Site at {location.address.split(',')[0]}"
            
            # Create basic site entry
            site = ParaglidingSite(
                site_name=site_name,
                location={"lat": lat, "lon": lon},
                elevation=elevation,
                wind_direction=[],  # To be filled by user
                difficulty_level="Unknown",  # To be filled by user
                launch_type="Unknown",  # To be filled by user
                best_seasons=[],  # To be filled by user
                content=f"Launch site located at {location.address}",
                tags=["new-site"]
            )
            
            return site
            
        except Exception as e:
            self.logger.error(f"Error creating site from coordinates: {str(e)}")
            return None

    async def _get_elevation(self, lat: float, lon: float) -> float:
        """Get elevation data for coordinates"""
        try:
            # You should implement this using an elevation API
            # For now, returning a placeholder
            return 0.0
        except Exception as e:
            self.logger.error(f"Error getting elevation: {str(e)}")
            return 0.0

    def bulk_process_sites(self, sites: List[ParaglidingSite]) -> Dict:
        """Process multiple sites in bulk"""
        results = {
            "successful": 0,
            "failed": 0,
            "errors": []
        }
        
        for site in tqdm(sites, desc="Processing sites"):
            try:
                self.process_site(site)
                results["successful"] += 1
            except Exception as e:
                results["failed"] += 1
                results["errors"].append({
                    "site": site.site_name,
                    "error": str(e)
                })
        
        return results

# Helper function to create sample data
def create_sample_data(output_file: str = "sample_sites.csv"):
    sample_data = {
        'site_name': [
            'Mount Baker Launch',
            'Columbia Gorge Site',
            'Coastal Ridge Launch'
        ],
        'latitude': [48.7767, 45.7117, 44.0582],
        'longitude': [-121.8144, -121.5190, -123.9197],
        'elevation': [1200, 800, 500],
        'wind_direction': [
            'N,NW',
            'E,SE',
            'W,SW'
        ],
        'difficulty_level': [
            'Advanced',
            'Intermediate',
            'Beginner'
        ],
        'launch_type': [
            'Mountain',
            'Ridge',
            'Coastal'
        ],
        'best_seasons': [
            'Summer,Fall',
            'Spring,Summer',
            'Summer'
        ],
        'content': [
            'High mountain launch with strong thermal activity...',
            'Ridge soaring site with consistent winds...',
            'Coastal site with smooth laminar airflow...'
        ],
        'tags': [
            'mountain,thermal,advanced',
            'ridge,thermal,intermediate',
            'coastal,beginner,smooth'
        ]
    }
    
    df = pd.DataFrame(sample_data)
    df.to_csv(output_file, index=False)
    print(f"Sample data exported to {output_file}")

if __name__ == "__main__":
    # Create sample data
    create_sample_data()
    
    # Initialize collector
    collector = ParaglidingSiteCollector()
    
    # Export template
    collector.export_template_csv()