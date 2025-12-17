# app.py
from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import os
import json
from agents.main import clean_provider  # Updated function name

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

ALLOWED_EXTENSIONS = {'csv', 'json', 'xlsx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Check if file was uploaded
        if 'file' not in request.files:
            return render_template("index.html", error="No file part")
        
        file = request.files['file']
        
        # If no file selected
        if file.filename == '':
            return render_template("index.html", error="No file selected")
        
        if file and allowed_file(file.filename):
            # Save the file
            filename = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filename)
            
            # Read the file based on extension
            file_ext = file.filename.rsplit('.', 1)[1].lower()
            
            try:
                if file_ext == 'csv':
                    df = pd.read_csv(filename)
                elif file_ext == 'json':
                    df = pd.read_json(filename)
                elif file_ext == 'xlsx':
                    df = pd.read_excel(filename)
                else:
                    return render_template("index.html", error="Unsupported file format")
                
                results = []
                total_providers = len(df)
                
                for idx, row in df.iterrows():
                    provider = row.to_dict()
                    
                    # Clean the provider data
                    result = clean_provider(provider)  # Updated function call
                    
                    results.append({
                        "id": idx + 1,
                        **result.cleaned_data,
                        "accuracy_score": result.accuracy_score,
                        "issues": result.issues,
                        "enriched_fields": result.enriched_fields if hasattr(result, 'enriched_fields') else []
                    })
                    
                    # Update progress (you could use websockets for real-time updates)
                    print(f"Processed {idx + 1}/{total_providers}")
                
                # Calculate statistics
                avg_accuracy = sum(r['accuracy_score'] for r in results) / len(results) if results else 0
                enriched_count = sum(1 for r in results if r.get('enriched_fields', []))
                
                return render_template("results.html", 
                                      results=results,
                                      filename=file.filename,
                                      total_providers=total_providers,
                                      avg_accuracy=round(avg_accuracy, 1),
                                      enriched_count=enriched_count)
                
            except Exception as e:
                return render_template("index.html", error=f"Error processing file: {str(e)}")
        
        return render_template("index.html", error="Invalid file type")
    
    return render_template("index.html")

@app.route("/api/clean", methods=["POST"])
def api_clean():
    """API endpoint for cleaning single provider"""
    data = request.json
    
    if not data or 'provider' not in data:
        return jsonify({"error": "No provider data provided"}), 400
    
    try:
        result = clean_provider(data['provider'])  # Updated function call
        
        return jsonify({
            "cleaned_data": result.cleaned_data,
            "issues": result.issues,
            "accuracy_score": result.accuracy_score,
            "enriched_fields": result.enriched_fields if hasattr(result, 'enriched_fields') else []
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/download/<format>", methods=["POST"])
def download_results(format):
    """Download cleaned results in specified format"""
    data = request.json
    
    if not data or 'results' not in data:
        return jsonify({"error": "No results data"}), 400
    
    results = data['results']
    
    try:
        df = pd.DataFrame(results)
        
        if format == 'csv':
            filename = "cleaned_providers.csv"
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            df.to_csv(filepath, index=False)
            return send_file(filepath, as_attachment=True)
        
        elif format == 'json':
            filename = "cleaned_providers.json"
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            df.to_json(filepath, orient='records', indent=2)
            return send_file(filepath, as_attachment=True)
        
        elif format == 'excel':
            filename = "cleaned_providers.xlsx"
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            df.to_excel(filepath, index=False)
            return send_file(filepath, as_attachment=True)
        
        else:
            return jsonify({"error": "Unsupported format"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health")
def health():
    return jsonify({"status": "healthy"})

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)