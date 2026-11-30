import pandas as pd
# import seaborn as sns
# import matploblib.pyplot as plt
result = pd.read_csv('merged_inspections_violations_zipcodes.csv', encoding = 'cp1252', dtype={'FACILITY ZIP': str})
westwood = pd.read_csv('westwood.csv', encoding='cp1252', dtype={'FACILITY ZIP': str})

by_place = westwood.groupby(['FACILITY NAME', 'FACILITY ADDRESS']).agg(
    violations=('VIOLATION CODE', 'count'), # Count of violations per facility
    inspections=('SERIAL NUMBER', 'nunique') # Count of unique inspections per facility
)

# print(by_place.head(10))
print(by_place.sort_values(by='violations', ascending=False).head(10))

# counts = westwood['VIOLATION DESCRIPTION'].value_counts(dropna=False)
# print(counts)

# types of violations (1 = good retail practices, 2 = minor violations, 4+.= major/critical violations)
violation_severity_ct = westwood['POINTS'].value_counts(dropna=False)
severe = westwood[westwood['POINTS'] >= 4]

severe_by_place = (
    severe.groupby(['FACILITY NAME', 'FACILITY ADDRESS']).agg(
    violations=('VIOLATION CODE', 'count'), 
    inspections=('SERIAL NUMBER', 'nunique') 
)).sort_values(by='violations', ascending=False)

# print(severe_by_place.sort_values(by='violations', ascending=False).head(10))

# print(westwood.sort_values(by='POINTS', ascending=False).head(10))

# print(westwood[westwood['FACILITY NAME'].str.contains()])

# print(severe_by_place.shape)

# corr_matrix = westwood.corr(method='pearson', numeric_only=True)
# print(corr_matrix)

