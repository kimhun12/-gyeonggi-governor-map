import time
import requests
import pandas as pd
from bs4 import BeautifulSoup

BASE_URL = "https://info.nec.go.kr/electioninfo/electionInfo_report.xhtml"
TOWN_URL = "https://info.nec.go.kr/bizcommon/selectbox/selectbox_townCodeJson.json"

HEADERS = {"User-Agent": "Mozilla/5.0"}

COMMON = {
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
    "sggTownCode": "-1",
    "checkCityCode": "-1",
    "x": "78",
    "y": "27",
}

cols = [
    "읍면동명", "구분", "선거인수", "투표수",
    "추미애", "양향자", "조응천", "홍성규", "김현욱",
    "후보자계", "무효투표수", "기권자수"
]

num_cols = cols[2:]

def clean_num(x):
    return int(str(x).replace(",", "").strip() or 0)

towns = requests.get(
    TOWN_URL,
    params={"electionId": "0020260603", "cityCode": "4100"},
    headers=HEADERS,
).json()["jsonResult"]["body"]

all_rows = []

for town in towns:
    code = town["CODE"]
    name = town["NAME"]
    print("수집 중:", code, name)

    payload = dict(COMMON)
    payload["townCode"] = code

    r = requests.post(BASE_URL, data=payload, headers=HEADERS)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    rows = []

    for tr in soup.select("#table01 tbody tr"):
        values = [td.get_text(strip=True) for td in tr.find_all("td")]
        if len(values) == 12:
            rows.append(values)

    df = pd.DataFrame(rows, columns=cols)

    df = df[df["구분"] == "계"].copy()
    df = df[~df["읍면동명"].str.contains("합계|거소투표|관외사전|잘못", na=False)]

    for c in num_cols:
        df[c] = df[c].apply(clean_num)

    df["시군구코드"] = code
    df["시군구"] = name
    df["추미애득표율"] = df["추미애"] / df["후보자계"] * 100
    df["양향자득표율"] = df["양향자"] / df["후보자계"] * 100
    df["격차"] = df["추미애득표율"] - df["양향자득표율"]
    df["승자"] = df["격차"].apply(lambda x: "추미애" if x > 0 else "양향자")

    print("  ->", len(df), "개")
    all_rows.append(df)

    time.sleep(0.2)

result = pd.concat(all_rows, ignore_index=True)
result.to_csv("gyeonggi_governor_emd_results.csv", index=False, encoding="utf-8-sig")

print("완료:", len(result), "개 읍면동")
print("CSV 저장 완료: gyeonggi_governor_emd_results.csv")