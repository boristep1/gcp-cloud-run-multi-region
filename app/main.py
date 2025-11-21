"""
Cloud Run application for public transport API
"""

import os
import logging
from datetime import datetime
from flask import Flask, jsonify, request
from google.cloud import firestore
from google.cloud import bigquery

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Get configuration from environment
PROJECT_ID = os.environ.get('PROJECT_ID')
REGION = os.environ.get('REGION', 'unknown')
ENVIRONMENT = os.environ.get('ENVIRONMENT', 'development')

# Initialize GCP clients
db = firestore.Client(project=PROJECT_ID)
bq_client = bigquery.Client(project=PROJECT_ID)

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'region': REGION,
        'environment': ENVIRONMENT,
        'timestamp': datetime.utcnow().isoformat()
    }), 200

@app.route('/ready', methods=['GET'])
def ready():
    """Readiness check endpoint"""
    try:
        # Check Firestore connectivity
        db.collection('_health').document('check').get()
        
        return jsonify({
            'status': 'ready',
            'region': REGION,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return jsonify({
            'status': 'not ready',
            'error': str(e)
        }), 503

@app.route('/v1/routes', methods=['GET'])
def get_routes():
    """Get available transport routes"""
    try:
        # Query Firestore for routes
        routes_ref = db.collection('routes')
        routes = []
        
        for doc in routes_ref.stream():
            route_data = doc.to_dict()
            route_data['id'] = doc.id
            routes.append(route_data)
        
        logger.info(f"Retrieved {len(routes)} routes from {REGION}")
        
        return jsonify({
            'routes': routes,
            'count': len(routes),
            'region': REGION,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving routes: {e}")
        return jsonify({
            'error': 'Failed to retrieve routes',
            'message': str(e)
        }), 500

@app.route('/v1/schedules', methods=['GET'])
def get_schedules():
    """Get transport schedules"""
    route_id = request.args.get('route_id')
    
    if not route_id:
        return jsonify({'error': 'route_id parameter required'}), 400
    
    try:
        # Query BigQuery for schedules
        query = f"""
            SELECT 
                schedule_id,
                route_id,
                departure_time,
                arrival_time,
                stops
            FROM `{PROJECT_ID}.transport.schedules`
            WHERE route_id = @route_id
            ORDER BY departure_time
        """
        
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("route_id", "STRING", route_id)
            ]
        )
        
        query_job = bq_client.query(query, job_config=job_config)
        results = query_job.result()
        
        schedules = [dict(row) for row in results]
        
        logger.info(f"Retrieved {len(schedules)} schedules for route {route_id} from {REGION}")
        
        return jsonify({
            'schedules': schedules,
            'count': len(schedules),
            'route_id': route_id,
            'region': REGION,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving schedules: {e}")
        return jsonify({
            'error': 'Failed to retrieve schedules',
            'message': str(e)
        }), 500

@app.route('/v1/status', methods=['GET'])
def get_status():
    """Get API status and metadata"""
    return jsonify({
        'service': 'transport-api',
        'version': '1.0.0',
        'region': REGION,
        'environment': ENVIRONMENT,
        'project_id': PROJECT_ID,
        'timestamp': datetime.utcnow().isoformat()
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=(ENVIRONMENT == 'development'))