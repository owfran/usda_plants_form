# Purpose
Create the search database for the UDEL campus plants survey on  ArcGIS Survey123.  \
I got my original dataset from https://hosted-datasets.gbif.org/datasets/usda.zip
The file contains a NameUsage.tsv and a VernacularName.tsv, generated from the USDA PLANTS Database's plantlst.txt.
The file contents were distributed as a Catalogue of Life Data Package (ColDP, version 2026-12-27) generated with conversion code 
developed by Markus Döring.  \
  \
  The NameUsage.csv is organized as an adjacency list, and VernacularName.csv is ordered like ID, common name, where the ID could be a species or Genus.
  \
  My code turns the 2 data sets into a data set focused on per species information.  \
  Each row is an species where status == "accepted" and contains ID, search term, vernacular name, scientific name, genus, family, rank, authorship.
  


# Function
