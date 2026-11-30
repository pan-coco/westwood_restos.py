import pandas as pd
import streamlit as st
import plotly.express as px

DATA_PATH = 'main/data/merged_inspections_violations_zipcodes.csv'
MAX_OPEN = 3        
PAGE_SIZE = 10      

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH, encoding='cp1252', dtype={'FACILITY ZIP': str})

# Ensure get_restaurants function accepts zipcode (int), city (str), or neighborhood (str) --> each corresponds
def get_restaurants(df, query):
    '''User input: zipcode, city, or neighborhood --> output: row of restaurants within area'''
    query = str(query).strip()

    zip_match = df['FACILITY ZIP'] == query
    city_match = df['FACILITY CITY'].str.upper() == query.upper()
    neighborhood_match = df['neighborhoods'].str.upper() == query.upper()

    rows = df[zip_match | city_match | neighborhood_match]
    return (
        rows[['FACILITY ID', 'FACILITY NAME', 'FACILITY ADDRESS', 'FACILITY ZIP']]
        .drop_duplicates('FACILITY ID')
        .sort_values('FACILITY ID')
        .reset_index(drop=True)
    )

# NOTE: some places (Westwood's 99 Ranch has multiple entries --> likely different sections, learn how to differentiate)

def get_stats(df, faculty_id):
    '''One restaurant -> numbers and chart data. Only called for open restaurants.'''
    rows = df[df['FACILITY ID'] == faculty_id]
    # Specifically chose 'VIOLATION CODE' for pi-chart (individual types of violation codes to be identified)
    viol = rows[rows['VIOLATION CODE'].notna()].copy()

    # Kept year as an integer
    viol['YEAR'] = pd.to_datetime(
        viol['ACTIVITY DATE'].str.strip(), format='mixed', errors='coerce').dt.year

    return {
        # used .nunique since one inspection can result in multiple violations
        'inspections': rows['SERIAL NUMBER'].nunique(),
        'violations': len(viol),
        'by_type': viol['VIOLATION DESCRIPTION'].value_counts(),
        'by_year': viol.groupby('YEAR').size(),
    }

def toggle(faculty_id):
    '''Button callback: open/close a restaurant, closes the least recently opened.'''
   # session state = streamlit's memory (within a session)
   # open_ids = expanded dropdown tables
    open_ids = st.session_state.open_ids
    if faculty_id in open_ids:
        open_ids.remove(faculty_id)
    else:
        open_ids.append(faculty_id)
        while len(open_ids) > MAX_OPEN:
            open_ids.pop(0)         


def show_details(df, faculty_id):
    stats = get_stats(df, faculty_id)

    c1, c2 = st.columns(2)
    c1.metric("Inspections", stats['inspections'])
    c2.metric("Violations", stats['violations'])

    if stats['violations'] == 0:
        # st.success provides green box for text
        st.success("No violations on record.")
        return

    by_type = stats['by_type']

    # to avoid displaying too many viol types, provide an 'other' section
    if len(by_type) > 8:                       
        top = by_type.head(8)
        by_type = pd.concat([top, pd.Series({'Other': by_type.iloc[8:].sum()})])

    pie = px.pie(names=by_type.index, values=by_type.values, title="Violations by type")
    st.plotly_chart(pie, key=f"pie_{faculty_id}")

    by_year = stats['by_year']
    if not by_year.empty:
        bar = px.bar(x=by_year.index.astype(int), y=by_year.values,
                     labels={'x': 'Year', 'y': 'Violations'}, title="Violations by year")
        
        # To only display whole number years (no 2024.5)
        bar.update_xaxes(dtick=1)
        st.plotly_chart(
            bar, 
            key=f"bar_{faculty_id}",
            width=300,
            selection_mode='lasso',
            config={'displayModeBar': True}
            )

# secondary search (by restaurant name), done after primary search (by zipcode/city/neighborhood)
def filter_by_name(restaurants, name):
    name = name.strip()
    if not name: 
        return restaurants
    return restaurants[restaurants['FACILITY NAME'].str.contains(name, case=False, na=False, regex=False)
]
    
# ---------------- front-end app ----------------
df = load_data()

if 'open_ids' not in st.session_state:
    st.session_state.open_ids = []
if 'last_query' not in st.session_state:
    st.session_state.last_query = ''

st.title(
    "LA Restaurant Lookup",
    anchor=False, 
    width='content',
    text_alignment='center'
    )

st.subheader(
    "Inspections and Violations ",
    anchor=False,
    divider='blue',
    width='content'
    )

query = st.text_input("Search by zip code, city, or neighborhood")

# When user makes new search, close everything and return to original page
if query != st.session_state.last_query:    
    st.session_state.last_query = query
    st.session_state.open_ids = []
    st.session_state.page = 1

if query:
    restaurants = get_restaurants(df, query)

    # Secondary search (by restaurant title)
    name_query = st.text_input("Filter these by restaurant name (optional)")
    restaurants = filter_by_name(restaurants, name_query)

    if restaurants.empty:
        st.warning(f"No restaurants found for '{query}'.")
    else:
        # Splitting into pages of 10
        total = len(restaurants)
        # To ensure any leftover values (that are ignored by floor division) get a page --> PAGE_SIZE + 1
        # To ensure whole numbers (like 20) or zero (0) get the right amount of pages, do (total - 1)
        pages = (total - 1) // PAGE_SIZE + 1
        st.write(f"{total} restaurants found (you can open up to {MAX_OPEN} at once)")

        page = st.number_input('Page', min_value=1, max_value=pages, step=1, key='page')
        current_page = restaurants.iloc[(page - 1) * PAGE_SIZE : page * PAGE_SIZE]

        # Displaying each restaurant + toggle button
        for index, row in current_page.iterrows():
            faculty_id = row['FACILITY ID']
            is_open = faculty_id in st.session_state.open_ids

            left, right = st.columns([4, 1])
            left.markdown(f"**{row['FACILITY NAME']}**  \n{row['FACILITY ADDRESS']}")
            right.button(
                "Hide ⬆" if is_open else "Details ⬇",
                key=f"btn_{faculty_id}",
                on_click=toggle,
                args=(faculty_id,),
            )

            if is_open:
                with st.container(border=True):
                    show_details(df, faculty_id)

