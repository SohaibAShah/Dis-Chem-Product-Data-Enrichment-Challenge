import pandas as pd
from typing import List, Dict, Any, Optional

class CatalogRetriever:
    def __init__(self, catalog_csv_path: str = "unlabelled_data.csv"):
        self.df = pd.read_csv(catalog_csv_path)
        # Pre-process brand and category for fast lookup
        self.df["brand_lower"] = self.df["T_BRAND"].fillna("").str.lower().str.strip()
        self.df["category_lower"] = self.df["T_CATEGORY"].fillna("").str.lower().str.strip()
        self.df["group_lower"] = self.df["category_group"].fillna("").str.lower().str.strip()

    def retrieve_similar(
        self, 
        brand: str, 
        category: str, 
        group: str = "", 
        product_name: str = "", 
        k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top k catalog items matching brand and category.
        Falls back gracefully if exact matches are fewer than k.
        """
        brand_l = (brand or "").lower().strip()
        cat_l = (category or "").lower().strip()
        group_l = (group or "").lower().strip()
        
        # 1. Match both brand and category
        sub = self.df[(self.df["brand_lower"] == brand_l) & (self.df["category_lower"] == cat_l)]
        
        # 2. If not enough, match brand and group
        if len(sub) < k:
            sub_group = self.df[(self.df["brand_lower"] == brand_l) & (self.df["group_lower"] == group_l)]
            sub = pd.concat([sub, sub_group]).drop_duplicates(subset=["record_id"])
            
        # 3. If still not enough, match just brand
        if len(sub) < k:
            sub_brand = self.df[self.df["brand_lower"] == brand_l]
            sub = pd.concat([sub, sub_brand]).drop_duplicates(subset=["record_id"])
            
        # 4. If brand not found at all, match category
        if len(sub) < k:
            sub_cat = self.df[self.df["category_lower"] == cat_l]
            sub = pd.concat([sub, sub_cat]).drop_duplicates(subset=["record_id"])
            
        results = []
        for _, row in sub.head(k).iterrows():
            item = {
                "record_id": row["record_id"],
                "Product Name": row["Product Name"],
                "Short Description": row["Short Description"],
                "Specifications": row["Specifications"],
                "Nutritional Information": row["Nutritional Information"]
            }
            results.append(item)
        return results

if __name__ == "__main__":
    retriever = CatalogRetriever()
    matches = retriever.retrieve_similar(brand="Purity", category="BABY PUREE'S", group="BABY FOOD AND FEEDING", k=2)
    print(f"Retrieved {len(matches)} matches for Purity:")
    for m in matches:
        print(" ", m["record_id"], ":", m["Product Name"])
