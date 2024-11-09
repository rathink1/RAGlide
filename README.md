# paRAGlide (PaRA-Gl) System
<div style="text-align: center;">
    <img src="./images/paRAGlide_logo.jpeg" alt="paRAGlide Logo" style="height: 300px; width: auto; object-fit: contain;" />
</div>

A Retrieval-Augmented Generation (RAG) system specifically designed for the paragliding community. This system helps pilots find and query information about launch sites, conditions, and safety information using advanced natural language processing. The integration of community feedback, real-time data sharing, and advanced weather forecasting for improving safety and accessibility in the sport is goal of this project.

## Architecture

1. **VectorDB (ChromaDB)**
   - Stores paragliding site embeddings
   - Enables efficient similarity-based site retrieval
   - Maintains metadata about launch sites and conditions

2. **Query Processing**
   - Location-aware search capabilities
   - Weather condition filtering
   - Difficulty level matching
   - Wind direction optimization

3. **Data Collection**
   - Automated collection from paragliding databases
   - Manual site data entry support
   - Community contribution features
   - Structured data validation

4. **Document Processing**
   - Site information summarization
   - Context-aware response generation
   - Safety information prioritization

## Prerequisites

- Python >= 3.9
- Redis
- Docker & Docker Compose (optional)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd RAGlide
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your OpenAI API key and other configurations
```

## Usage

### Using Docker

1. Start the services:
```bash
docker-compose up -d
```

2. Access the API:
- API documentation: http://localhost:8000/docs
- API endpoints: http://localhost:8000/api/v1/...

### Local Development

1. Start Redis:
```bash
redis-server
```

2. Run the application:
```bash
uvicorn app.main:app --reload
```

### Example API Usage

```python
import requests

# Add a new site
site_data = {
    "site_name": "Mount Hood Launch",
    "location": {"lat": 45.3731, "lon": -121.6959},
    "elevation": 3429,
    "wind_direction": ["S", "SW"],
    "difficulty_level": "Advanced",
    "launch_type": "Ridge",
    "best_seasons": ["Summer", "Fall"],
    "content": "Mountain launch site with strong thermal activity...",
    "tags": ["mountain", "thermal", "advanced"]
}

response = requests.post(
    "http://localhost:8000/api/v1/sites/add",
    json=site_data
)

# Query sites
query_data = {
    "query": "What are good beginner-friendly sites with south wind direction?",
    "location": {"lat": 45.3731, "lon": -121.6959},
    "distance_km": 100,
    "difficulty_level": "Beginner",
    "wind_direction": "S"
}

response = requests.post(
    "http://localhost:8000/api/v1/query",
    json=query_data
)

# Find nearby sites
response = requests.get(
    "http://localhost:8000/api/v1/sites/nearby",
    params={
        "lat": 45.3731,
        "lon": -121.6959,
        "radius_km": 50
    }
)
```

## Project Structure

```
paragliding_rag/
├── README.md
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── scripts/
│   ├── init_db.py
│   └── collect_sites.py
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database/
│   ├── models/
│   ├── services/
│   ├── api/
│   └── utils/
└── tests/
```

## Features

- **Site Information**
  - Detailed launch site data
  - Elevation and coordinates
  - Wind direction requirements
  - Difficulty levels
  - Seasonal information

- **Search Capabilities**
  - Location-based search
  - Difficulty filtering
  - Wind condition matching
  - Natural language queries

- **Safety Features**
  - Condition-based recommendations
  - Experience level warnings
  - Site-specific safety notes
  - Weather consideration alerts

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- ChromaDB for vector storage
- OpenAI for natural language processing
- Paragliding Earth for site data
- The paragliding community for valuable input


## Package Installation Issues

### Troubleshooting

- **Dependency Conflicts**: If you encounter dependency conflicts during installation, update the following in requirements.txt: `pydantic>=1.9,<2.0.0`, `fastapi>=0.85.1`, and `uvicorn>=0.18.3`. These updates are needed for compatibility with chromadb 0.3.22.

#### Pandas Installation Failures
- pandas 1.3.3 requires numpy during its build process - install numpy first using `pip install numpy`
- pandas 1.3.3 might not be fully compatible with Python 3.10 - use `pip install pandas>=1.4.0` instead
- Outdated pip version can cause issues - upgrade using `python -m pip install --upgrade pip`