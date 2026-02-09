"""
Flask Web Application for Commodity Tracker
Deploy this to Heroku, AWS, Google Cloud, or Azure
"""

from flask import Flask, jsonify, send_file, request
from flask_cors import CORS
import os
import sys

# Import our commodity tracker modules
from commodity_tracker import (
    CommodityDataFetcher, 
    PriceAnalyzer, 
    CostEstimator,
    ReportGenerator
)

app = Flask(__name__)
CORS(app)  # Enable CORS for API requests

# Configuration
app.config['DEBUG'] = os.environ.get('FLASK_ENV') == 'development'


@app.route('/')
def index():
    """Serve the main web interface"""
    try:
        return send_file('commodity_tracker_web.html')
    except FileNotFoundError:
        return jsonify({
            'error': 'Web interface not found',
            'message': 'Please ensure commodity_tracker_web.html is in the same directory'
        }), 404


@app.route('/api/prices', methods=['GET'])
def get_prices():
    """
    API endpoint to get current commodity prices
    Returns JSON with prices, predictions, and cost analysis
    """
    try:
        # Check if real API keys are available
        use_mock = not bool(
            os.environ.get('ALPHA_VANTAGE_KEY') or 
            os.environ.get('METALS_API_KEY')
        )
        
        # Fetch data
        fetcher = CommodityDataFetcher(use_mock_data=use_mock)
        price_data = fetcher.fetch_historical_prices()
        
        # Analyze
        analyzer = PriceAnalyzer(price_data)
        comparison_df = analyzer.calculate_changes()
        predictions = analyzer.predict_next_month()
        
        # Calculate costs
        current_prices = comparison_df.set_index('Material')['Current_Month'].to_dict()
        estimator = CostEstimator(current_prices, predictions)
        current_cost, predicted_cost, percent_change = estimator.calculate_device_cost()
        breakdown_df = estimator.get_material_breakdown()
        
        return jsonify({
            'success': True,
            'data_source': 'mock' if use_mock else 'api',
            'timestamp': price_data['timestamp'] if isinstance(price_data, dict) else None,
            'prices': comparison_df.to_dict('records'),
            'predictions': predictions,
            'cost_analysis': {
                'current_cost': current_cost,
                'predicted_cost': predicted_cost,
                'percent_change': percent_change,
                'breakdown': breakdown_df.to_dict('records')
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/device-cost/<device_type>', methods=['GET'])
def get_device_cost(device_type):
    """
    Get cost analysis for specific device type
    Supported: thermostat, speaker, camera, hub
    """
    try:
        # Validate device type
        valid_devices = ['thermostat', 'speaker', 'camera', 'hub']
        if device_type not in valid_devices:
            return jsonify({
                'error': f'Invalid device type. Must be one of: {", ".join(valid_devices)}'
            }), 400
        
        # Fetch data
        fetcher = CommodityDataFetcher(use_mock_data=True)
        price_data = fetcher.fetch_historical_prices()
        
        analyzer = PriceAnalyzer(price_data)
        comparison_df = analyzer.calculate_changes()
        predictions = analyzer.predict_next_month()
        
        current_prices = comparison_df.set_index('Material')['Current_Month'].to_dict()
        
        # Device-specific material requirements
        device_materials = {
            'thermostat': {'Copper': 0.5, 'Tin': 0.05, 'Silver': 0.002, 'Gold': 0.0005},
            'speaker': {'Copper': 0.3, 'Tin': 0.04, 'Silver': 0.001, 'Gold': 0.0003},
            'camera': {'Copper': 0.4, 'Tin': 0.06, 'Silver': 0.0015, 'Gold': 0.0004},
            'hub': {'Copper': 0.6, 'Tin': 0.07, 'Silver': 0.0025, 'Gold': 0.0006}
        }
        
        materials = device_materials[device_type]
        
        # Calculate costs
        current_cost = sum(current_prices[m] * q for m, q in materials.items())
        predicted_cost = sum(predictions[m] * q for m, q in materials.items())
        percent_change = ((predicted_cost - current_cost) / current_cost) * 100
        
        return jsonify({
            'success': True,
            'device_type': device_type,
            'materials': materials,
            'current_cost': round(current_cost, 2),
            'predicted_cost': round(predicted_cost, 2),
            'percent_change': round(percent_change, 2)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'service': 'commodity-tracker',
        'version': '2.0'
    })


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration (without sensitive data)"""
    return jsonify({
        'data_source': 'API' if os.environ.get('ALPHA_VANTAGE_KEY') else 'Mock',
        'has_alpha_vantage': bool(os.environ.get('ALPHA_VANTAGE_KEY')),
        'has_metals_api': bool(os.environ.get('METALS_API_KEY')),
        'environment': os.environ.get('FLASK_ENV', 'production')
    })


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Endpoint not found',
        'message': 'Please check the API documentation'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500


if __name__ == '__main__':
    # Get port from environment (for cloud platforms)
    port = int(os.environ.get('PORT', 5000))
    
    # Run the app
    app.run(
        host='0.0.0.0',
        port=port,
        debug=app.config['DEBUG']
    )
