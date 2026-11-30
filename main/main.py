import pandas as pd

inspections = pd.read_csv('Environmental_Health_Restaurant_and_Market_Inspections.csv', encoding = 'cp1252', dtype={'FACILITY ZIP': str})
violations = pd.read_csv('Environmental_Health_Restaurant_and_Market_Violations.csv', encoding = 'cp1252')
zipcodes = pd.read_csv('la_city_zip_neighborhoods.csv', encoding = 'cp1252', dtype={'zip': str})

# left join the inspections and violations df (then left join the zipcodes df)
result = pd.merge(inspections, violations, on='SERIAL NUMBER', how='left')
result = pd.merge(result, zipcodes, left_on='FACILITY ZIP', right_on='zip', how='left')
result.drop('zip', axis=1, inplace=True)

# # Practice 1)
# result['neighborhoods'] = result['neighborhoods'].fillna('Unknown')
# print(result['neighborhoods'].head(15))

# # Practice 2a)
# unknown_ct = (result['neighborhoods'] == 'Unknown').sum()
# print(f"Number of neighborhoods listed as unknown: {unknown_ct} out of {len(result)}")

# # Practice 2b)
# top5_zipcodes = result.groupby(['FACILITY ZIP']).agg(
#     violations=('VIOLATION CODE', 'count'), 
# )
# print(top5_zipcodes.sort_values(by='violations', ascending=False).head(5))

# top5_neighrborhoods = result.groupby('neighborhoods').agg(
#     violations=('VIOLATION CODE', 'count'),
# )
# print(top5_neighrborhoods.sort_values(by='violations', ascending=False).head(5))

# Practice 3
# westwood = result[result['neighborhoods'] == 'Westwood']
# westwood = result[result['FACILITY ZIP'] == '90024']
# print(westwood.shape)

# westwood.to_csv('westwood.csv', index=False, encoding='cp1252')

    # result.value_counts
# save a result to a new csv file
# result.to_csv('merged_inspections_violations_zipcodes.csv', index=False)
# merged = pd.read_csv('merged_inspections_violations_zipcodes.csv', encoding = 'cp1252', dtype={'FACILITY ZIP': str})


# filter by zip code and violations ?
# westwood (90024), sawtelle (90025), ktown (90006)

# westwood_violations = merged[(merged['FACILITY ZIP'] == '90024') & (merged['VIOLATION DESCRIPTION'].notnull())]

# facility zip, merge with zip code with neighborhood name 
# rank neighborhoods by number of ßviolations (more violations = higher rank)