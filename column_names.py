import csv
with open('data/prepared/sites/site_locations.csv', 'r') as f:
    reader = csv.DictReader(f)
    print(list(next(reader).keys()))
    