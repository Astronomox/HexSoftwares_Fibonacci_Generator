"""
Fibonacci Generator - Flask API
Author: Abdullahi Oriola
Professional Python backend with RESTful API

Optimized for Vercel serverless deployment
FREE DEPLOYMENT: No cost, scales automatically, includes HTTPS
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from flask import Flask, send_from_directory


import sys

# Set default recursion limit higher for large integer operations
sys.setrecursionlimit(2000) 

app = Flask(__name__)
CORS(app) # Enable Cross-Origin Resource Sharing for API calls
app = Flask(__name__, static_folder='static')

class FibonacciEngine:
    """
    High-performance Fibonacci sequence generator.
    
    Features:
    - O(n) time complexity
    - Input validation
    - Statistics calculation
    - Golden ratio approximation
    """
    
    @staticmethod
    def generate(n: int) -> dict:
        """
        Generate Fibonacci sequence with complete statistics.
        
        Args:
            n (int): Number of terms to generate (1-50)
            
        Returns:
            dict: Contains sequence, statistics, and success status
            
        Raises:
            ValueError: If input is invalid
            
        Example:
            >>> FibonacciEngine.generate(5)
            {
                'success': True,
                'sequence': [0, 1, 1, 2, 3],
                'stats': {...}
            }
        """
        # Validation Layer
        if not isinstance(n, int):
            raise ValueError("Terms must be an integer")
        
        if n <= 0:
            raise ValueError("Please enter a positive number")
        
        if n > 50:
            raise ValueError("Maximum 50 terms allowed")
        
        # Generation Layer - Iterative approach (optimal)
        sequence = []
        a, b = 0, 1
        
        for _ in range(n):
            sequence.append(a)
            a, b = b, a + b
        
        # Statistics Layer
        stats = FibonacciEngine._calculate_stats(sequence)
        
        return {
            'success': True,
            'sequence': sequence,
            'stats': stats,
            'message': f'Successfully generated {n} Fibonacci terms'
        }
    
    @staticmethod
    def _calculate_stats(sequence: list) -> dict:
        """
        Calculate comprehensive statistics for the sequence.
        
        Args:
            sequence (list): Fibonacci sequence
            
        Returns:
            dict: Statistical information
        """
        # Only calculate Golden Ratio if there are at least 3 terms (F(2)/F(1) = 1/1 = 1)
        # We look at the last two terms, which are sequence[-1] and sequence[-2]
        golden_ratio = 0
        if len(sequence) >= 3 and sequence[-2] != 0:
            golden_ratio = round(sequence[-1] / sequence[-2], 6)
        
        return {
            'first_term': sequence[0],
            'last_term': sequence[-1],
            'total_terms': len(sequence),
            'sum': sum(sequence),
            'max_value': max(sequence),
            'golden_ratio': golden_ratio
        }


# ============================================
# ROUTES
# ============================================

@app.route('/')
def home():
    """
    Render the main application page.
    
    Returns:
        HTML: Rendered index.html template
    """
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def generate_api():
    """
    API endpoint to generate Fibonacci sequence.
    
    Request Body (JSON):
        {
            "terms": int  // Number of terms (1-50)
        }
    
    Response (JSON):
        Success:
        {
            "success": true,
            "sequence": [0, 1, 1, 2, 3, ...],
            "stats": {
                "first_term": 0,
                "last_term": 34,
                "total_terms": 10,
                "sum": 88,
                "max_value": 34,
                "golden_ratio": 1.618034
            },
            "message": "Successfully generated 10 Fibonacci terms"
        }
        
        Error:
        {
            "success": false,
            "error": "Error message here"
        }
    
    Status Codes:
        200: Success
        400: Bad request (invalid input)
        500: Server error
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided in request body'
            }), 400
        
        terms = data.get('terms')
        
        if terms is None:
            return jsonify({
                'success': False,
                'error': 'Missing required parameter: "terms"'
            }), 400
        
        try:
            terms = int(terms)
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'Terms must be a valid integer'
            }), 400
        
        # Call the generation engine
        result = FibonacciEngine.generate(terms)
        return jsonify(result), 200
        
    except ValueError as e:
        # Validation errors (from FibonacciEngine)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except Exception as e:
        # Unexpected server errors
        print(f"Server Error: {e}", file=sys.stderr)
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500


@app.route('/favicon.ico')
def favicon():
    return send_from_directory(app.static_folder, 'favicon.ico', mimetype='image/vnd.microsoft.icon')

@app.route('/api/health', methods=['GET'])
def health():
    """
    Health check endpoint for monitoring and debugging.
    
    Returns:
        JSON: Service status information
        
    Example:
        GET /api/health
        Response: {"status": "healthy", "service": "Fibonacci Generator API"}
    """
    return jsonify({
        'status': 'healthy',
        'service': 'Fibonacci Generator API',
        'version': '1.0.0',
        'author': 'Abdullahi Oriola'
    }), 200


# Error handlers (for clean API responses)

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


# ============================================
# APPLICATION ENTRY POINT
# ============================================

if __name__ == '__main__':
    # Development server (local testing only)
    # In production, Vercel uses its own WSGI server
    app.run(
        debug=True,
        host='0.0.0.0',
        port=5000
    )