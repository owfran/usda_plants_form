import csv
import pandas

fixes = {"\x81": "ü","\x8f": "Å","\x9b": "ó","\x9c": "ú","\xad": "í","\xff": "á",}

data1 = pandas.read_csv("NameUsage.csv",skiprows=1, dtype=str, keep_default_na=False,encoding="latin1").replace(fixes, regex=False)# skips first row, making new first the col name
nu = data1[data1["col:status"].str.strip().str.lower() == "accepted"].copy() #NameUsage
data2 = pandas.read_csv("VernacularName.csv",skiprows=1, dtype=str, keep_default_na=False,encoding="latin1").replace(fixes, regex=False)# same skip here
vn = data2.copy() #VernacularName

"""
# find error causing x81 character

for fname in ["NameUsage.csv", "VernacularName.csv"]:
    with open(fname, "rb") as f:
        for line_num, raw in enumerate(f, start=1):
            if b"\x81" in raw:
                print(fname, f"line {line_num}:", raw)
"""
"""
# find empty names in vernacular

empty_names = vn[vn["col:name"].str.strip() == ""]
print(f"Empty col:name rows: {len(empty_names)}")
print(empty_names.head(20))
# verified no missing names
"""

"""
rank_by_id = nu.set_index("col:ID")["col:rank"].str.strip().str.lower()

nu_rank = nu["col:rank"].str.strip().str.lower()
nu["parent_rank"] = nu["col:parentID"].map(rank_by_id).fillna("(missing)")

hits = nu[
    nu_rank.isin(["variety", "subspecies"])
    & (nu["parent_rank"] == "species")
].copy()

print(f"variety/subspecies with species parent: {len(hits)}")
print(
    hits[
        ["col:ID", "col:parentID", "col:rank", "parent_rank", "col:scientificName"]
    ].head(20)
)

# Breakdown of every parent rank for accepted variety and subspecies rows
print("\nAll parent ranks for accepted variety/subspecies:")
print(nu.loc[nu_rank.isin(["variety", "subspecies"]), "parent_rank"].value_counts())
"""
"""
Understanding Rules of database.
Vernacular name has no empty cells (yay!).
Ranks in the NameUsage might be empty when they should not, so instead I will determine rank my parent ID.
When parentID is a genus, then rank = col:rank, which might be empty.
ID on the level where parentID is a genus, matches an unique ID in vernacular name.

I should try to traverse top down:
x where ID beginds with "fam:" # families top
    y where parentID == x # genus. genus can be a gen:... or a code like KRIGI
        z where parentID == y #species, variety, subspecie, or blank.
            use z.ID
"""
#KRBIG,KRBIB,subspecies,Krigia biflora subsp. glandulifera,(Fernald) Iltis,,synonym,
matches = nu[nu["col:parentID"].str.strip() == "KRBI"].head(5)
print(matches.to_string())
matches = nu[nu["col:parentID"].str.strip() == "KRBIB"].head(5)
print(matches.to_string())
matches = nu[nu["col:parentID"].str.strip() == "KRBIV"].head(5)
print(matches.to_string())
matches = nu[nu["col:parentID"].str.strip() == "KRCA"].head(5)
print(matches.to_string())
matches = nu[nu["col:parentID"].str.strip() == "KRDA"].head(5)
print(matches.to_string())
print("---\n")

matches = nu[nu["col:parentID"].str.strip() == "KRIGI"].head(5)
print(matches.to_string())
print("---\n")


matches = nu[nu["col:parentID"].str.strip() == "fam:Asteraceae"].head(5)
print(matches.to_string())
print("\n")

"""
#SOMI2
#SOMIF
#SOMIM
matches = nu[nu["col:ID"].str.strip() == "SOMI2"].head(5)
print(matches.to_string())
print("\n")
matches = nu[nu["col:ID"].str.strip() == "SOMIF"].head(5)
print(matches.to_string())
print("\n")
matches = nu[nu["col:ID"].str.strip() == "SOMIM"].head(5)
print(matches.to_string())
print("\n")
"""