import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from shiny.express import input, render, ui

# Using shiny for more visually-appealing double bar graph + user-interactive

westwood = pd.read_csv('main/data/westwood.csv', encoding='cp1252', dtype={'FACILITY ZIP': str})
los_angeles = pd.read_csv('main/data/merged_inspections_violations_zipcodes.csv', encoding='cp1252', dtype={'FACILITY ZIP': str})

def yearly_cts(df):
    years = pd.to_datetime(df['ACTIVITY DATE'].str.strip(), format='mixed', errors='coerce').dt.year
    viol = df[df['VIOLATION STATUS'].notna()]
    return viol.groupby(years[viol.index]).size()

# westwood['ACTIVITY DATE'] = pd.to_datetime(westwood['ACTIVITY DATE'].str.strip(), format='mixed', errors='coerce').dt.year
# los_angeles['ACTIVITY DATE'] = pd.to_datetime(los_angeles['ACTIVITY DATE'].str.strip(), format='mixed', errors='coerce').dt.year

# westwood_yearly_ct = westwood.groupby(['ACTIVITY DATE'])['VIOLATION STATUS'].count()
# los_angeles_yearly_ct = los_angeles.groupby(['ACTIVITY DATE'])['VIOLATION STATUS'].count()

combined_cts = (
    pd.DataFrame({
        'Westwood' : yearly_cts(westwood), 
        'Los Angeles' : yearly_cts(los_angeles),
})
.fillna(0)
.astype(int)
.rename_axis('Year')
.reset_index()
)

# Automatically grab the two area names from the columns (excluding 'Year')
area_1_name, area_2_name = 'Westwood', 'Los Angeles'
min_year, max_year = int(combined_cts['Year'].min()), int(combined_cts['Year'].max())

ui.page_opts(title="Violations Comparison by Year", fillable=True)

with ui.sidebar():
    ui.input_slider(
        "year_range", "Select Year Range:",
        min=min_year, max=max_year, value=[min_year, max_year], sep="",
    )

@render.plot
def violations_chart():
    start_year, end_year = input.year_range()
    filtered_df = combined_cts[combined_cts['Year'].between(start_year, end_year)]

    x = np.arange(len(filtered_df))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 5))
    bars1 = ax.bar(x - width / 2, filtered_df[area_1_name], width, label=area_1_name, color="#2b5c8f")
    bars2 = ax.bar(x + width / 2, filtered_df[area_2_name], width, label=area_2_name, color="#d95f02")

    ax.set_ylabel("Number of Violations")
    ax.set_xlabel("Year")
    ax.set_title(f"Annual Violations: {area_1_name} vs. {area_2_name}")
    ax.set_xticks(x)
    ax.set_xticklabels(filtered_df['Year'])
    ax.legend()
    ax.margins(y=0.15)
    ax.bar_label(bars1, padding=3)
    ax.bar_label(bars2, padding=3)

    fig.tight_layout()
    return fig