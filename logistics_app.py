import streamlit as st
import pandas as pd
import altair as alt
import numpy as np

# Load datasets
inventory = pd.read_csv("warehouse_inventory.csv")
orders = pd.read_csv("orders.csv")
routes = pd.read_csv("routes_distance.csv")
fleet = pd.read_csv("vehicle_fleet.csv")
delivery = pd.read_csv("delivery_performance.csv")
costs = pd.read_csv("cost_breakdown.csv")
feedback = pd.read_csv("customer_feedback.csv")

st.title("Comprehensive Logistics Dashboard")

# 1. Inventory Overview
st.header("Inventory Levels Across Warehouses")
st.bar_chart(inventory.groupby('Warehouse_ID')['Current_Stock_Units'].sum())

# 2. Fleet Capacity and Status
st.header("Fleet Distribution by Vehicle Type & Status")
fleet_type_status = fleet.groupby(['Vehicle_Type', 'Status']).size().reset_index(name='Count')
c1 = alt.Chart(fleet_type_status).mark_bar().encode(
    x='Vehicle_Type:N',
    y='Count:Q',
    color='Status:N'
)
st.altair_chart(c1, use_container_width=True)

st.header("Fleet Utilization (Available vs. Non-Available)")
fleet['AvailableFlag'] = np.where(fleet['Status'] == 'Available', 'Available', 'Not Available')
avail_summary = fleet.groupby('AvailableFlag').size().reset_index(name='Count')
c1b = alt.Chart(avail_summary).mark_arc().encode(
    theta='Count:Q',
    color='AvailableFlag:N'
)
st.altair_chart(c1b, use_container_width=True)

# 3. Delivery Performance by Carrier
st.header("Delivery Performance by Carrier")
carrier_status = delivery.groupby(['Carrier', 'Delivery_Status']).size().reset_index(name='Count')
c2 = alt.Chart(carrier_status).mark_bar().encode(
    x='Carrier:N',
    y='Count:Q',
    color='Delivery_Status:N'
)
st.altair_chart(c2, use_container_width=True)

st.header("Average Delivery Cost per Order by Carrier")
merged_del = pd.merge(delivery, orders, on="Order_ID")
avg_cost_carrier = merged_del.groupby('Carrier')['Delivery_Cost_INR'].mean().reset_index()
c2b = alt.Chart(avg_cost_carrier).mark_bar().encode(
    x='Carrier:N',
    y='Delivery_Cost_INR:Q'
)
st.altair_chart(c2b, use_container_width=True)

# 4. Route Distance vs. Traffic Delay
st.header("Route Distance vs. Traffic Delay")
c3 = alt.Chart(routes).mark_circle(size=60, opacity=0.5).encode(
    x='Distance_KM:Q',
    y='Traffic_Delay_Minutes:Q',
    color=alt.Color('Weather_Impact:N', legend=alt.Legend(title="Weather Impact")),
    tooltip=['Distance_KM', 'Traffic_Delay_Minutes', 'Weather_Impact']
)
st.altair_chart(c3, use_container_width=True)

# 5. Order Value by Priority
st.header("Order Value by Priority")
c4 = alt.Chart(orders).mark_boxplot().encode(
    x='Priority:N',
    y='Order_Value_INR:Q'
)
st.altair_chart(c4, use_container_width=True)

# 6. Logistics Cost Breakdown (Bar + Pie)
st.header("Logistics Cost Breakdown (Sample)")
cost_long = costs.melt(id_vars=['Order_ID'], var_name='Cost_Category', value_name='Cost_Value_INR')
cost_sum = cost_long.groupby('Cost_Category')['Cost_Value_INR'].sum().reset_index()
c5 = alt.Chart(cost_sum).mark_bar().encode(
    x='Cost_Category:N',
    y='Cost_Value_INR:Q'
)
st.altair_chart(c5, use_container_width=True)

st.subheader("Logistics Cost Composition (Pie)")
c5_pie = alt.Chart(cost_sum).mark_arc().encode(
    theta=alt.Theta(field="Cost_Value_INR", type="quantitative"),
    color=alt.Color(field="Cost_Category", type="nominal"),
    tooltip=['Cost_Category', 'Cost_Value_INR']
)
st.altair_chart(c5_pie, use_container_width=True)

# 6b. Correlation Matrix for Cost Columns
st.header("Correlation Heatmap for Cost Fields")
costfields = ['Fuel_Cost', 'Labor_Cost', 'Vehicle_Maintenance', 'Insurance', 'Packaging_Cost', 'Technology_Platform_Fee', 'Other_Overhead']
corr = costs[costfields].corr()
corr_long = corr.reset_index().melt('index')
heatmap = alt.Chart(corr_long).mark_rect().encode(
    x=alt.X('index:N', title=None),
    y=alt.Y('variable:N', title=None),
    color=alt.Color('value:Q', scale=alt.Scale(scheme='redblue')),
    tooltip=['index','variable','value']
)
st.altair_chart(heatmap, use_container_width=True)

# 6c. Top 10 Most Expensive Orders
st.header("Top 10 Most Expensive Orders")
costs['Total_Cost'] = costs[costfields].sum(axis=1)
top10 = costs[['Order_ID', 'Total_Cost']].sort_values(by='Total_Cost', ascending=False).head(10)
st.bar_chart(top10.set_index('Order_ID'))

# 7. Customer Ratings by Issue Category
st.header("Customer Ratings by Issue Category")
c6 = alt.Chart(feedback).mark_boxplot().encode(
    x='Issue_Category:N',
    y='Rating:Q'
)
st.altair_chart(c6, use_container_width=True)

st.subheader("Customer Ratings Distribution")
rating_hist = alt.Chart(feedback).mark_bar().encode(
    x=alt.X('Rating:Q', bin=alt.Bin(maxbins=10)),
    y='count():Q'
)
st.altair_chart(rating_hist, use_container_width=True)

# 8. Orders Requiring Special Handling
st.header("Orders Requiring Special Handling")
special_orders = orders[orders['Special_Handling'] == True]
st.dataframe(special_orders)

# 9. Fleet CO2 Emissions Distribution
st.header("CO2 Emissions by Vehicle Type")
c7 = alt.Chart(fleet).mark_boxplot().encode(
    x='Vehicle_Type:N',
    y='CO2_Emissions_Kg_per_KM:Q'
)
st.altair_chart(c7, use_container_width=True)

# --- Alternatives for Order Value vs. Delivery Cost ---

st.header("Average Delivery Cost by Priority")
merged_priority = pd.merge(orders, delivery, on="Order_ID")
priority_avg = merged_priority.groupby('Priority')['Delivery_Cost_INR'].mean().reset_index()
c_priority = alt.Chart(priority_avg).mark_bar().encode(
    x='Priority:N',
    y='Delivery_Cost_INR:Q'
)
st.altair_chart(c_priority, use_container_width=True)

st.header("Delivery Cost Distribution by Product Category")
merged_product = pd.merge(orders, delivery, on="Order_ID")
c_prod = alt.Chart(merged_product).mark_boxplot().encode(
    x='Product_Category:N',
    y='Delivery_Cost_INR:Q'
)
st.altair_chart(c_prod, use_container_width=True)

st.header("Distribution of Delivery Cost Values")
hist = alt.Chart(merged_priority).mark_bar().encode(
    x=alt.X('Delivery_Cost_INR:Q', bin=alt.Bin(maxbins=30)),
    y='count():Q'
)
st.altair_chart(hist, use_container_width=True)

st.header("Average Delivery Cost by Customer Segment")
merged_segment = pd.merge(orders, delivery, on="Order_ID")
segment_avg = merged_segment.groupby('Customer_Segment')['Delivery_Cost_INR'].mean().reset_index()
c_segment_bar = alt.Chart(segment_avg).mark_bar().encode(
    x='Customer_Segment:N',
    y='Delivery_Cost_INR:Q'
)
st.altair_chart(c_segment_bar, use_container_width=True)
