import sys
import json
import os

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    terms = ["நீரிழிவு", "இதய நோய்", "இரத்த சோகை", "உயர் இரத்த அழுத்தம்", "சிறுநீரக செயலிழப்பு"]
    
    file_path = os.path.join(os.path.dirname(__file__), "outputs", "r3_ta.json")
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return
        
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    json_str = json.dumps(data, ensure_ascii=False)
    
    print("Checking for specific Tamil terms in r3_ta.json:")
    all_found = True
    for term in terms:
        if term in json_str:
            print(f"✅ Found: {term}")
        else:
            print(f"❌ Missing: {term}")
            all_found = False
            
    if all_found:
        print("\nAll expected Tamil terms were found in the output.")
    else:
        print("\nSome Tamil terms were missing from the output.")
        
if __name__ == "__main__":
    main()
