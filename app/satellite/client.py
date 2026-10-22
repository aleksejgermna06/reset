import os
import httpx
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

class CopernicusClient:
    def __init__(self):
        self.base_url = "https://catalogue.dataspace.copernicus.eu/odata/v1"
        self.client = httpx.Client(timeout=60.0)

    def search_sentinel2(
        self,
        geometry: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        max_cloud_cover: float = 20.0
    ) -> Dict[str, Any]:
        if start_date is None:
            start_date = datetime.utcnow() - timedelta(days=30)
        if end_date is None:
            end_date = datetime.utcnow()

        query = (
            f"{self.base_url}/Products?"
            f"$filter=Collection/Name eq 'SENTINEL-2' and "
            f"ContentDate/Start ge {start_date.isoformat()}Z and "
            f"ContentDate/Start le {end_date.isoformat()}Z and "
            f"OData.CSC.Intersects(area=geography'SRID=4326;{geometry}') and "
            f"Attributes/OData.CSC.DoubleAttribute/any(att:att/Name eq 'cloudCover' and att/Value le {max_cloud_cover})"
            f"&$orderby=ContentDate/Start desc"
            f"&$top=1"
        )

        response = self.client.get(query)
        response.raise_for_status()
        return response.json()

    def download_product(self, product_id: str, output_path: str) -> str:
        download_url = f"{self.base_url}/Products({product_id})/$value"
        response = self.client.get(download_url, follow_redirects=True)
        response.raise_for_status()

        with open(output_path, 'wb') as f:
            f.write(response.content)

        return output_path