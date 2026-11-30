import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

westwood = pd.read_csv('main/data/westwood.csv', encoding='cp1252', dtype={'FACILITY ZIP': str})
los_angeles = pd.read_csv('main/data/merged_inspections_violations_zipcodes.csv', encoding='cp1252', dtype={'FACILITY ZIP': str})

# # Comparing number of inspections
# westwood['ACTIVITY DATE'] = pd.to_datetime(westwood['ACTIVITY DATE'].str.strip(), format='mixed', errors='coerce').dt.strftime('%Y')
# los_angeles['ACTIVITY DATE'] = pd.to_datetime(los_angeles['ACTIVITY DATE'].str.strip(), format='mixed', errors='coerce').dt.strftime('%Y')

# westwood_ins_yearly_ct = westwood.groupby(['ACTIVITY DATE'])['SERIAL NUMBER'].count()
# los_angeles__ins_yearly_ct = los_angeles.groupby(['ACTIVITY DATE'])['SERIAL NUMBER'].count()

# print(westwood_yearly_ct)
# print(los_angeles_yearly_ct)

# # Comparing number of violations
westwood['ACTIVITY DATE'] = pd.to_datetime(westwood['ACTIVITY DATE'].str.strip(), format='mixed', errors='coerce').dt.strftime('%Y')
los_angeles['ACTIVITY DATE'] = pd.to_datetime(los_angeles['ACTIVITY DATE'].str.strip(), format='mixed', errors='coerce').dt.strftime('%Y')

westwood_yearly_ct = westwood.groupby(['ACTIVITY DATE'])['VIOLATION STATUS'].count()
los_angeles_yearly_ct = los_angeles.groupby(['ACTIVITY DATE'])['VIOLATION STATUS'].count()

combined_cts = pd.DataFrame({
    'Westwood' : westwood_yearly_ct,
    'Los Angeles' : los_angeles_yearly_ct
})

serial_numbers = combined_cts.index
x = np.arange(len(serial_numbers))
width = 0.35

fig, ax = plt.subplots(figsize=(10, 5))
rects1 = ax.bar(x - width/2, combined_cts['Westwood'], width, label='Westwood', color='#1f77b4')
rects2 = ax.bar(x + width/2, combined_cts['Los Angeles'], width, label='Los Angeles', color='#FFD700')


ax.set_ylabel('Number of Inspections')
ax.set_xlabel('Year (2023-2026)')
ax.set_title('Inspection Counts by Area')
ax.set_xticks(x)
ax.set_xticklabels(serial_numbers, rotation=45, ha='right')
ax.legend()

ax.bar_label(rects1, padding=3)
ax.bar_label(rects2, padding=3)

plt.tight_layout()
plt.show()


plt.figure(figsize = (6,4))
plt.hist(
    [westwood, los_angeles],
    bins = 15,
    label = ['Westwood', 'Los Angeles'],
    color=['#1f77b4', '#ff7f0e'],
    edgecolor='black'
)

plt.xlabel('Inspections')
plt.ylabel('Amount')
plt.title('Amount of Inspections Done (Westwood vs. Los Angeles')
plt.legend()
plt.show()
