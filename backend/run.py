# run.py — Start the Flask development server
# Usage: python run.py

from app import create_app

app = create_app()

if __name__ == '__main__':
    # debug=True enables auto-reload and error pages
    # host='0.0.0.0' makes it accessible on the local network
    app.run(debug=True, host='0.0.0.0', port=5000)
