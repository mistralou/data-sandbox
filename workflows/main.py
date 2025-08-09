import truststore
truststore.inject_into_ssl()
import requests as r
import json
import pathlib
import polars as pl


## setup query
query: str = "chocolate"
url: str = "https://world.openfoodfacts.org/cgi/search.pl"
headers: dict = {"User-Agent": "api-training (contact: jeremie.souid@gmail.com)"}

params = {
    "search_terms": query,
    "search_simple": 1,
    "action": "process",
    "json": 1,
    "page_size": 1000,
    "fields": "code,product_name,brands,countries,nutriscore_grade,nutriments,ingredients_text"
}

## [!] 10 req/min for all search queries
response=r.get(url, headers=headers, params=params, timeout=30)

data: dict = response.json()

print(response.status_code)
print(response.headers.get("content-type"))
print(response.json().keys())
print("Total produits trouvés :", data["count"])
print("Produits récupérés :",len(data["products"]))
print(data["page_count"])

products = data["products"]
print(type(products), len(products))
first_product = products[0]
print(type(first_product), first_product.keys())

rows = []
for p in products[:5]:
    rows.append({
        "code": p.get("code"),
        "product_name": p.get("product_name"),
        "brands": p.get("brands"),
        "nutriscore_grade": p.get("nutriscore_grade")
    })

## gestion des exports

output_dir = pathlib.Path("./data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

df = pl.DataFrame(rows)
parquet_path = output_dir /"data.parquet"
df.write_parquet(parquet_path)

product_path = output_dir / "product.json"
with open(product_path,"w",encoding="utf-8") as f:
    json.dump(products,f,ensure_ascii=False,indent=2)

data_path = output_dir / "data.json"
with open(data_path,"w",encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

