import streamlit as st
import init

# initialize Google Sheet instance
gsheet = init.get_gsheet_instance()

# Set the page layout to 'wide'
st.set_page_config(
page_title="My App",
layout="centered", # Options: 'centered' or 'wide'
initial_sidebar_state="collapsed"
)

st.title("🌊 :blue[*River*] *Waste* Calculator", text_alignment="center")

@st.cache_data
def get_dataframe(spreadsheet_id:str, sheet_name:str):
    return gsheet.read_all_data(spreadsheet_id, sheet_name)

main_df = get_dataframe("1iJv5jau_CKsZI3seiZp5N3TWDgeSjxTgNuNWQKaJ_TQ", "(Dummy) 5. Data Tabulation")
currency_df = get_dataframe("1iJv5jau_CKsZI3seiZp5N3TWDgeSjxTgNuNWQKaJ_TQ", "(Dummy) Currency")

col1, col2 = st.columns(2)

with col1:
    country = st.selectbox("Country", options=sorted(set([row['country'] for row in main_df])))

with col2:
    city = st.selectbox("City", options=sorted(set([row['city'] for row in main_df if row['country'] == country])))

col3, col4 = st.columns(2)

with col3:
    currency = st.segmented_control(
        "Currency", options=sorted(set([row['designated_currency'] for row in currency_df])), default="EUR", width='stretch')
with col4:
    default_rate = float(next(
        (row['exchange_rate'] for row in currency_df if row['designated_currency'] == currency), 1.0))
    key = f"exchange_rate_{currency}"
    if key not in st.session_state:
        st.session_state[key] = default_rate
    exchange_rate = st.number_input(
        f"Exchange Rate EUR to {currency}",
        min_value=0.0,
        # value=st.session_state[key],
        key=key,
    )

scenario = st.radio(
    "What's your waste management scenario?",
    ["Scenario 1: Direct-to-Landfill", "Scenario 2: Direct-to-Intermediate-Facility", "Scenario 3: Development-of-Intermediate-Facility"],
    captions=[
        "Explanation S1.",
        "Explanation S2.",
        "Explanation S3.",
    ]
    , width='stretch'
)

col5, col6 = st.columns(2)
with col5:
    key = "annual_river_waste"
    annual_river_waste = st.number_input(
        "Annual River Waste (tonne/year)"
        , key=key
        , min_value=0.0
        , value=st.session_state.get(key, 0.0))
    if key not in st.session_state:
        st.session_state[key] = annual_river_waste
with col6:
    key = "loading_frequency"
    loading_frequency = st.number_input(
        "Loading Frequency (times/week)"
        , min_value=0
        , max_value=100
        , value=st.session_state.get(key, 0)
        , step=1
        # , format="%d%%"
        , key=key
        , disabled= True if "Scenario 3:" in scenario else False
    )
    if key not in st.session_state:
        st.session_state[key] = loading_frequency

col7, col8, col9 = st.columns(3)

# get city score based on country and city selection
city_score = [tc['city_score'] for tc in main_df if tc['country'] == country and tc['city'] == city][0]
with col7:
    key = "transport_cost_per_tonnes"
    transport_cost = [tc['transport_cost_per_ton_in_eur'] for tc in main_df if tc['country'] == country and tc['city'] == city][0] * city_score * exchange_rate
    transport_cost_per_tonnes = st.number_input(
        f"Transport Cost ({currency}/tonne)"
        , min_value=0.0
        , value=transport_cost
        , disabled= True if "Scenario 3:" in scenario else False
    )   

with col8:
    key = "landfill_cost_per_tonnes"
    landfill_cost = [tc['landfill_cost_per_ton_in_eur'] for tc in main_df if tc['country'] == country and tc['city'] == city][0] * city_score * exchange_rate
    landfill_cost_per_tonnes = st.number_input(
        f"Landfill Gate Fee ({currency}/tonne)"
        , min_value=0.0
        , value=landfill_cost
        # , key=key
        , disabled= True if "Scenario 3:" in scenario else False
    )
    # if key not in st.session_state:
    #     st.session_state[key] = landfill_cost_per_tonnes

with col9:
    key = "intermediate_treatment_cost_per_tonnes"
    intermediate_treatment_cost = [tc['intermediate_treatment_fee_per_ton_in_usd'] for tc in main_df if tc['country'] == country and tc['city'] == city][0] * city_score * exchange_rate
    intermediate_treatment_cost_per_tonnes = st.number_input(
        f"Treatment Gate Fee ({currency}/tonne)"
        , min_value=0.0
        , value=intermediate_treatment_cost
        # , key=key
        , disabled= True if "Scenario 3:" in scenario else False
    )
    # if key not in st.session_state:
    #     st.session_state[key] = intermediate_treatment_cost_per_tonnes

col10, col11 = st.columns(2)
with col10:
    key = "facility_capex" 
    facility_capex = [tc['Intermediate Treatment Facility CAPEX/ton'] for tc in main_df if tc['country'] == country and tc['city'] == city][0] * city_score * exchange_rate
    intermediate_facility_capex = st.number_input(
        f"Intermediate Facility CAPEX ({currency}/tonne)"
        , min_value=0.0
        , value=facility_capex
        # , key=key
        , disabled= True if "Scenario 3:" not in scenario else False
    )
    if key not in st.session_state:
        st.session_state[key] = intermediate_facility_capex

with col11:
    key = "facility_opex" 
    facility_opex = [tc['Intermediate Treatment Facility OPEX/ton'] for tc in main_df if tc['country'] == country and tc['city'] == city][0] * city_score * exchange_rate
    intermediate_facility_opex = st.number_input(
        f"Intermediate Facility OPEX ({currency}/tonne)"
        , min_value=0.0
        , value=facility_opex
        # , key=key
        , disabled= True if "Scenario 3:" not in scenario else False
    )
    if key not in st.session_state:
        st.session_state[key] = intermediate_facility_opex

st.write("---")
st.header("💰 Cost Summary")
total_opex_per_month = (annual_river_waste / 12) * ((transport_cost_per_tonnes + landfill_cost_per_tonnes if "Scenario 1:" in scenario else intermediate_treatment_cost_per_tonnes) if "Scenario 3:" not in scenario else intermediate_facility_opex)
cost_per_ton = total_opex_per_month / (annual_river_waste / 12) if annual_river_waste > 0 else 0.0
st.metric(f"Total OPEX per Month ({currency})", f"{total_opex_per_month:,.2f}", delta=None, help="Total operational expenditure per month.")
st.metric(f"Cost per Tonne ({currency})", f"{cost_per_ton:,.2f}", delta=None, help="Operational cost per tonne of river waste managed.")
if "Scenario 3:" in scenario:
    total_capex = annual_river_waste * intermediate_facility_capex
    st.metric(f"Total CAPEX ({currency})", f"{total_capex:,.2f}", delta=None, help="Total capital expenditure for developing the intermediate facility.")
else:
    cost_per_trip = total_opex_per_month / (loading_frequency * 4) if loading_frequency > 0 else 0.0
    st.metric(f"Cost per Trip ({currency})", f"{cost_per_trip:,.2f}", delta=None, help="Operational cost per loading trip.")
st.write("---")
st.header("📊 Cost Breakdown")
import matplotlib.pyplot as plt
labels = []
sizes = []
if "Scenario 1:" in scenario:
    labels = ['Transport Cost', 'Landfill Gate Fee']
    sizes = [transport_cost_per_tonnes, landfill_cost_per_tonnes]
elif "Scenario 2:" in scenario:
    labels = ['Transport Cost', 'Treatment Gate Fee']
    sizes = [transport_cost_per_tonnes, intermediate_treatment_cost_per_tonnes]
elif "Scenario 3:" in scenario:
    labels = ['Facility CAPEX (per tonne)', 'Facility OPEX (per tonne)']
    sizes = [intermediate_facility_capex, intermediate_facility_opex]
fig1, ax1 = plt.subplots()
ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=plt.cm.Paired.colors)
ax1.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
st.pyplot(fig1)