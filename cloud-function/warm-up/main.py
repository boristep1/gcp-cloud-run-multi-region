"""
Cloud Function to warm up Cloud Run instances before traffic spikes
"""

import os
import requests
import logging
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cloud Run service URLs (set via environment variables)
CLOUD_RUN_URLS = [
    os.environ.get('CLOUD_RUN_URL_EUROPE'),
    os.environ.get('CLOUD_RUN_URL_US'),
    os.environ.get('CLOUD_RUN_URL_ASIA'),
]

def warm_up_region(url):
    """Send warm-up requests to a single region"""
    if not url:
        return {'status': 'skipped', 'reason': 'URL not configured'}
    
    results = {
        'url': url,
        'successful': 0,
        'failed': 0,
        'errors': []
    }
    
    # Send 10 requests to warm up instances
    for i in range(10):
        try:
            response = requests.get(
                f"{url}/health",
                timeout=5,
                headers={'User-Agent': 'CloudFunction-WarmUp/1.0'}
            )
            
            if response.status_code == 200:
                results['successful'] += 1
                logger.info(f"Warm-up request {i+1}/10 to {url}: SUCCESS")
            else:
                results['failed'] += 1
                results['errors'].append(f"HTTP {response.status_code}")
                logger.warning(f"Warm-up request {i+1}/10 to {url}: HTTP {response.status_code}")
                
        except requests.exceptions.Timeout:
            results['failed'] += 1
            results['errors'].append("Timeout")
            logger.error(f"Warm-up request {i+1}/10 to {url}: TIMEOUT")
            
        except Exception as e:
            results['failed'] += 1
            results['errors'].append(str(e))
            logger.error(f"Warm-up request {i+1}/10 to {url}: ERROR - {e}")
    
    return results

def warm_up_cloud_run(request):
    """
    Cloud Function entry point
    Triggered by Cloud Scheduler via HTTP
    """
    start_time = datetime.utcnow()
    
    logger.info("Starting Cloud Run warm-up process")
    
    # Warm up all regions in parallel
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(warm_up_region, url): url for url in CLOUD_RUN_URLS}
        results = []
        
        for future in as_completed(futures):
            results.append(future.result())
    
    end_time = datetime.utcnow()
    duration = (end_time - start_time).total_seconds()
    
    # Aggregate results
    total_successful = sum(r['successful'] for r in results)
    total_failed = sum(r['failed'] for r in results)
    
    response = {
        'status': 'completed',
        'timestamp': end_time.isoformat(),
        'duration_seconds': duration,
        'summary': {
            'total_requests': total_successful + total_failed,
            'successful': total_successful,
            'failed': total_failed
        },
        'regions': results
    }
    
    logger.info(f"Warm-up completed in {duration}s: {total_successful} successful, {total_failed} failed")
    
    return response, 200
