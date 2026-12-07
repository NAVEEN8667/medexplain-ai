import requests
import json

base_url = 'http://localhost:8000/api'

# 1. Upload
print("Uploading...")
with open('test_report.pdf', 'rb') as f:
    files = {'file': f}
    upload_resp = requests.post(f"{base_url}/upload", files=files)
    
if upload_resp.status_code != 200:
    print("Upload failed:", upload_resp.status_code, upload_resp.text)
    exit(1)

upload_data = upload_resp.json()
print("Upload success:", upload_data)

# 2. Analyze
print("\nAnalyzing...")
analyze_payload = {
    "file_path": upload_data['file_path'],
    "filename": upload_data['filename']
}
analyze_resp = requests.post(f"{base_url}/analyze", json=analyze_payload)

if analyze_resp.status_code != 200:
    print("Analyze failed:", analyze_resp.status_code, analyze_resp.text)
else:
    print("Analyze success:", json.dumps(analyze_resp.json(), indent=2))
