import requests

print("Testing /metrics...")
res = requests.get("http://localhost:8000/metrics")
print(res.status_code)
if res.status_code == 200:
    print(list(res.json().keys()))

print("\nTesting /analyze-audio (with empty invalid file)...")
try:
    with open("dummy.mp3", "wb") as f:
        f.write(b"dummy audio data")
    
    with open("dummy.mp3", "rb") as f:
        res = requests.post("http://localhost:8000/analyze-audio", files={"file": ("dummy.mp3", f, "audio/mpeg")})
    
    print(res.status_code)
    print(res.text[:500])
except Exception as e:
    print(f"Error: {e}")
