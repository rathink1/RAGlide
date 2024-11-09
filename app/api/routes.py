from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import (
    ParaglidingSite,
    QueryRequest,
    QueryResponse,
    SiteResponse
)
from app.services.query_service import QueryService
from app.services.data_collection import ParaglidingSiteCollector
from typing import List

router = APIRouter()
query_service = QueryService()
site_collector = ParaglidingSiteCollector()

@router.post("/sites/add", response_model=dict)
async def add_site(site: ParaglidingSite):
    try:
        # Process and store the site
        chunks_processed = site_collector.process_site(site)
        return {
            "message": f"Site {site.site_name} added successfully",
            "chunks_processed": chunks_processed
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/query", response_model=QueryResponse)
async def query_sites(request: QueryRequest):
    try:
        # Build query parameters
        where = {}
        if request.difficulty_level:
            where["difficulty_level"] = request.difficulty_level
        if request.wind_direction:
            where["wind_direction"] = {"$contains": request.wind_direction}
        
        # Query the database
        results = query_service.db.query(
            query_texts=[request.query],
            n_results=request.n_results,
            where=where
        )
        
        # Filter by location if provided
        if request.location:
            valid_indices = query_service.filter_by_location(
                results,
                request.location.dict(),
                request.distance_km
            )
            
            documents = [results['documents'][0][i] for i in valid_indices]
            metadatas = [results['metadatas'][0][i] for i in valid_indices]
            distances = [results['distances'][0][i] for i in valid_indices]
        else:
            documents = results['documents'][0]
            metadatas = results['metadatas'][0]
            distances = results['distances'][0]
        
        # Generate context and response
        context = "\n".join([
            f"Site: {meta['site_name']}\n"
            f"Elevation: {meta['elevation']}m\n"
            f"Wind Directions: {meta['wind_direction']}\n"
            f"Content: {doc}\n"
            for doc, meta in zip(documents[:5], metadatas[:5])
        ])
        
        answer = query_service.generate_response(request.query, context)
        
        # Format response
        sites = [
            SiteResponse(
                site_name=meta["site_name"],
                location={
                    "lat": meta["latitude"],
                    "lon": meta["longitude"]
                },
                elevation=meta["elevation"],
                wind_direction=meta["wind_direction"].split(","),
                difficulty_level=meta["difficulty_level"],
                content=doc,
                relevance_score=1 - dist
            )
            for doc, meta, dist in zip(documents, metadatas, distances)
        ]
        
        return QueryResponse(answer=answer, sites=sites)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sites/nearby", response_model=List[SiteResponse])
async def get_nearby_sites(lat: float, lon: float, radius_km: float = 50.0):
    try:
        results = query_service.db.query(
            query_texts=[""],
            n_results=100
        )
        
        valid_indices = query_service.filter_by_location(
            results,
            {"lat": lat, "lon": lon},
            radius_km
        )
        
        sites = []
        seen_sites = set()
        
        for i in valid_indices:
            meta = results['metadatas'][0][i]
            site_name = meta["site_name"]
            
            if site_name not in seen_sites:
                sites.append(
                    SiteResponse(
                        site_name=site_name,
                        location={
                            "lat": meta["latitude"],
                            "lon": meta["longitude"]
                        },
                        elevation=meta["elevation"],
                        wind_direction=meta["wind_direction"].split(","),
                        difficulty_level=meta["difficulty_level"],
                        content=results['documents'][0][i],
                        relevance_score=1.0
                    )
                )
                seen_sites.add(site_name)
        
        return sites
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))