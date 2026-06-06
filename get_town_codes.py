
import requests

url = "https://info.nec.go.kr/bizcommon/selectbox/selectbox_townCodeJson.json"

params = {
    "electionId": "0020260603",
    "cityCode": "4100",
}

r = requests.get(url, params=params, headers={"User-Agent": "Mozilla/5.0"})
print(r.status_code)
print(r.text[:3000])