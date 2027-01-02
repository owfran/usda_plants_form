import csv
import pandas
"""
original data tree in style of 3 deep next, where first col is ID and second col is parentID
A:
B:A
C:A
D:B
E:C

need to create new data where rows go 
D,B,A
E,C,A
"""
fixes = {"\x81": "ü","\x8f": "Å","\x9b": "ó","\x9c": "ú","\xad": "í","\xff": "á",}

data1 = pandas.read_csv("NameUsage.csv",skiprows=1, dtype=str, keep_default_na=False,encoding="latin1").replace(fixes, regex=False)# skips first row, making new first the col name
nu = data1[data1["col:status"].str.strip().str.lower() == "accepted"].copy() #NameUsage
data2 = pandas.read_csv("VernacularName.csv",skiprows=1, dtype=str, keep_default_na=False,encoding="latin1").replace(fixes, regex=False)# same skip here
vn = data2.copy() #VernacularName

"""
vn["col:name"] selects the single column named "col:name", returning a 'pandas series' (one value per row, 
    sharing the same row index as vn.
vn["col:name"].str.strip() :  .str makes the next step (in this case .strip()) act on the individual parts of the series.
    vn["col:name"].str.strip() is a new pandas series with no end whitespace.
dataframe[series <operator> operand] makes a series based on the data frame filtered by series <operator> operand

https://pandas.pydata.org/docs/reference/api/pandas.Series.map.html

"""
def how_many_fams():
    fams = nu[nu["col:ID"].str.strip().str.startswith("fam:")]
    print(len(fams))
    #548
#how_many_fams()
def how_many_gens():
    gens = nu[nu["col:ID"].str.strip().str.startswith("gen:")]
    print(len(gens))
    #227
#how_many_gens()
# less gens than fams, unless not all gens start with fam:
def how_many_gens_based_on_parent():
    gens = nu[nu["col:parentID"].str.strip().str.startswith("fam:")]
    print(len(gens))
    #5083
#how_many_gens_based_on_parent()


def all_species_3_deep():
    # in the species depth, sometimes rank is 'species','subspecies','vareity', or empty.
    # use the vernacular name to ID when something is at species depth, (43778-2) = 43776 rows
    IDs = vn["col:taxonID"].str.strip()
    # pandas.Series creates a look up table (dictionary) where col:ID is the key and col:parent:ID is the value.
    # sets empty spaces to nothing and not empty strings.
    parent_of = pandas.Series(nu["col:parentID"].str.strip().replace("", pandas.NA).values,index=nu["col:ID"].str.strip(),)
    # X.map(Y) is when a pandas series X called .map with lookup Y. 
    parent = IDs.map(parent_of)                  # looks up parent using IDs, parent of species
    grandparent = parent.map(parent_of)          # looks up grantparent parent, parent of genus
    great_grandparent = grandparent.map(parent_of)  # looks up great_grandparent using grandparent, parent of family (should be empty)

    has_parents = parent.notna().all() #all species have genus
    has_grandparents = grandparent.notna().all() #all genus have fams
    has_great_grandparents = great_grandparent.isna().all() # all fame shave no parents.
    print(has_parents) #true
    print(has_grandparents) #false
    print(has_great_grandparents) #true
    print("\n")
    #find which rows have no grandparents
    missing_gp = grandparent.isna()
    print("Count:", missing_gp.sum())
    print(vn[missing_gp])
    #turns out VernacularName.csv lists genusIDs and speciesID.
#all_species_3_deep()

def build_new_csv():
    IDs = vn["col:taxonID"].str.strip() # id series from vn
    nu_ids = nu["col:ID"].str.strip() # id series from nu

    # make lookup table of parents on nu_ids
    parent_of = pandas.Series(nu["col:parentID"].str.strip().replace("", pandas.NA).values,index=nu_ids,)
    # make lookup table of scientific names on nu_ids
    name_of = pandas.Series(nu["col:scientificName"].str.strip().values, index=nu_ids,)
    # make lookup table of ranks on nu_ids, might be blank
    rank_of = pandas.Series(nu["col:rank"].str.strip().values, index=nu_ids,)
    # make lookup table of acceptedness
    accepted_of = pandas.Series(nu["col:status"].str.strip().values, index=nu_ids,)
    # make lookup table of authors
    authors_of = pandas.Series(nu["col:authorship"].str.strip().values, index=nu_ids,)
    # make lookip tbal of IDs
    #ID_of = pandas.Series(nu["col:ID"].str.strip().values, index=nu_ids,)

    parent = IDs.map(parent_of) # genus ID
    grandparent = parent.map(parent_of) # family ID

    is_accepted = IDs.map(accepted_of) == "accepted"

    filter = grandparent.notna() & is_accepted #filters out ID matching to genus ranks. ID matching to ranks at family or less than species dont exist.
    
    vn_name = vn["col:name"].str.strip() # series of names from vn
    nu_name = IDs.map(name_of) # series of names from nu

    ranks = IDs.map(rank_of)
    authors = IDs.map(authors_of)

    out = pandas.DataFrame({
        "ID": IDs[filter],
        "name_search":vn_name[filter] + " (" + nu_name[filter] + ")",
        "vernacular_name": vn_name[filter],
        "scientific_name": nu_name[filter],
        "genus": parent.map(name_of)[filter],
        "family": grandparent.map(name_of)[filter],
        "rank": ranks[filter],
        "authors": authors[filter],
    })
    # only run below if also dropping authors
    # out = out.drop_duplicates(subset=["sci_name"], keep="first").drop(columns=["sci_name"]) # using easy drop duplicates

    out.to_csv("species.csv", index=False)

#build_new_csv()