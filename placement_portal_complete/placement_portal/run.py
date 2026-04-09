#!/usr/bin/env python3
"""
Placement Portal Application Runner

This script initializes and runs the Flask application.
"""

import os
import sys

# Add the project directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app

app = create_app()

if __name__ == '__main__':
    # Run in debug mode for development
    # Set debug=False in production
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', '5000')),
        debug=True
    )
