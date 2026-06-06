import requests
import pandas as pd

url = "https://info.nec.go.kr/electioninfo/electionInfo_report.xhtml"

payload = {
    "electionId": "0020260603",
    "requestURI": "/electioninfo/0020260603/vc/vccp08.jsp",
    "topMenuId": "VC",
    "secondMenuId": "VCCP08",
    "menuId": "VCCP08",
    "statementId": "VCCP08_#00",
    "electionCode": "3",
    "cityCode": "4100",
    "sggCityCode": "-1",
    "townCodeFromSgg": "-1",
    "townCode": "4101",
    "sggTownCode": "-1",
    "checkCityCode": "-1",
    "x": "78",
    "y": "27",
}

headers = {
    "User-Agent": "Mozilla/5.0"
}

r = requests.post(url, data=payload, headers=headers)

print("status:", r.status_code)
print("html length:", len(r.text))

try:
    tables = pd.read_html(r.text)
    print("tables found:", len(tables))

    for i, table in enumerate(tables):
        print(f"\n=== TABLE {i} ===")
        print(table.head())

except Exception as e:
    print("ERROR:", e)