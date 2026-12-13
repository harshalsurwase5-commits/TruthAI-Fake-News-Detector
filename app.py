"""Flask adapter matching the report architecture. Install requirements.txt first."""
import os
from flask import Flask, jsonify, request, send_from_directory
from .analysis import analyze, metadata
from .model import ROOT
app=Flask(__name__,static_folder=None)
app.config['MAX_CONTENT_LENGTH']=90000
@app.after_request
def headers(response):
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'"
    # Set FRONTEND_ORIGIN on Railway to your exact Vercel origin, e.g. https://truthai.vercel.app
    allowed_origins={x.strip().rstrip('/') for x in os.getenv('FRONTEND_ORIGIN','').split(',') if x.strip()}
    origin=request.headers.get('Origin','').rstrip('/')
    if origin and origin in allowed_origins:
        response.headers['Access-Control-Allow-Origin']=origin
        response.headers['Vary']='Origin'
        response.headers['Access-Control-Allow-Methods']='GET, POST, OPTIONS'
        response.headers['Access-Control-Allow-Headers']='Content-Type'
        response.headers['Access-Control-Max-Age']='600'
    return response
@app.get('/')
def index():return send_from_directory(ROOT/'frontend','index.html')
@app.get('/<path:name>')
def static_files(name):
    if name not in {'style.css','app.js','favicon.svg','index.html'}:return jsonify(error='Not found'),404
    return send_from_directory(ROOT/'frontend',name)
@app.get('/api/health')
def health():return jsonify(status='ok',engine='TF-IDF + logistic regression')
@app.route('/api/model', methods=['GET', 'OPTIONS'])
def model():return jsonify(metadata())
@app.route('/api/analyze', methods=['POST', 'OPTIONS'])
def run_analysis():
    if not request.is_json:return jsonify(error='Use application/json'),415
    try:return jsonify(analyze(request.get_json(silent=True)))
    except ValueError as e:return jsonify(error=str(e)),400
    except Exception:return jsonify(error='Analysis unavailable. Try again.'),500
@app.errorhandler(413)
def too_large(e):return jsonify(error='Request too large'),413
if __name__=='__main__':app.run(host='127.0.0.1',port=int(os.getenv('PORT','8000')))
