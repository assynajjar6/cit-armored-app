import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="CIT Financial Model – Mixed Soft-Skin & Armored",
    layout="wide"
)

st.title("💰 Cash-in-Transit Financial Model – Mixed Soft-Skin & Armored Fleet")

st.markdown(
    "This app reproduces the logic of your **CIT DASHBOARD ARMORED.xlsx** model. "
    "You can adjust all key assumptions from the *Inputs* sheet and the app "
    "rebuilds the *Monthly Cash Flow*, *Annual Cash Flow*, and *Dashboard KPIs*."
)

# ---------- GLOBAL INPUTS (SIDEBAR) ----------

with st.sidebar:
    st.header("Global assumptions")
    start_year = st.number_input("Start year", value=2026, step=1)
    projection_years = st.number_input("Projection years", min_value=1, max_value=10, value=5, step=1)
    months_per_year = 12

    st.header("Initial fleet")
    initial_soft = st.number_input("Initial soft-skin vehicles", value=3, min_value=0, step=1)
    initial_armored = st.number_input("Initial armored vehicles", value=0, min_value=0, step=1)

    st.header("CIT scaling")
    max_vehicles = st.number_input("Max vehicles for CIT scaling", value=10, min_value=1, step=1)

tabs = st.tabs(["Inputs", "Cash Flows", "Dashboard"])

# ---------- INPUTS TAB ----------

with tabs[0]:
    st.subheader("Revenue & pricing assumptions")

    c1, c2, c3 = st.columns(3)
    with c1:
        std_rev_per_stop = st.number_input("Standard revenue per stop (USD)", value=50.0, step=1.0)
        working_days = st.number_input("Working days per month", value=22, step=1)
        stops_per_vehicle_base = st.number_input("Stops per vehicle per day (base)", value=6, step=1)
    with c2:
        share_standard = st.number_input("Share of standard per-stop revenue", value=0.40, min_value=0.0, max_value=1.0, step=0.05)
        share_contracts = st.number_input("Share of monthly contracts revenue", value=0.40, min_value=0.0, max_value=1.0, step=0.05)
        share_privileged = st.number_input("Share of privileged / volume / one-off", value=0.20, min_value=0.0, max_value=1.0, step=0.05)
    with c3:
        share_atm_1_3 = st.number_input("Share of ATM revenue (Years 1–3)", value=0.00, min_value=0.0, max_value=1.0, step=0.05)
        share_atm_4_5 = st.number_input("Share of ATM revenue (Years 4–5)", value=0.15, min_value=0.0, max_value=1.0, step=0.05)
        rev_growth_per_year = st.number_input("Revenue growth per year (after year 5)", value=0.0, step=0.01, format="%.2f")

    st.markdown("#### Per-vehicle monthly revenue by year (used directly in cash-flow)")
    cy1, cy2, cy3, cy4, cy5 = st.columns(5)
    with cy1:
        rev_y1 = st.number_input("Year 1", value=4285.714286, step=100.0)
    with cy2:
        rev_y2 = st.number_input("Year 2", value=5454.545455, step=100.0)
    with cy3:
        rev_y3 = st.number_input("Year 3", value=6666.666667, step=100.0)
    with cy4:
        rev_y4 = st.number_input("Year 4", value=8596.491228, step=100.0)
    with cy5:
        rev_y5 = st.number_input("Year 5", value=9916.666667, step=100.0)

    st.divider()
    st.subheader("Salaries & HR")

    s1, s2, s3 = st.columns(3)
    with s1:
        crew_salary_per_guard = st.number_input("Crew salary per guard (monthly)", value=800.0, step=50.0)
        crew_members_per_vehicle = st.number_input("Crew members per vehicle", value=3, min_value=1, step=1)
    with s2:
        dispatcher_salary = st.number_input("Dispatcher salary (monthly)", value=1100.0, step=50.0)
        supervisor_salary = st.number_input("Security & training supervisor salary", value=1800.0, step=50.0)
    with s3:
        manager_salary = st.number_input("CIT manager salary", value=2600.0, step=50.0)
        assistant_salary = st.number_input("Assistant / additional manager salary", value=2000.0, step=50.0)

    s4, s5 = st.columns(2)
    with s4:
        bonus_pct_y12 = st.number_input("Bonus / incentive % (Years 1–2)", value=0.05, min_value=0.0, max_value=1.0, step=0.01, format="%.2f")
    with s5:
        bonus_extra_from_y3 = st.number_input("Additional bonus % from Year 3", value=0.05, min_value=0.0, max_value=1.0, step=0.01, format="%.2f")

    st.divider()
    st.subheader("Direct OPEX & insurance")

    o1, o2, o3 = st.columns(3)
    with o1:
        fuel_per_vehicle = st.number_input("Fuel per vehicle per month", value=250.0, step=10.0)
        maint_per_vehicle = st.number_input("Maintenance per vehicle per month", value=75.0, step=10.0)
    with o2:
        comm_tracking_per_vehicle = st.number_input("Comms & tracking per vehicle per month", value=90.0, step=5.0)
        motor_ins_per_vehicle_year = st.number_input("Motor insurance per vehicle per year", value=900.0, step=50.0)
    with o3:
        workplace_ins_per_guard_year = st.number_input("Workplace accident per crew member per year", value=200.0, step=10.0)
        cost_inflation_per_year = st.number_input("Cost inflation per year (for OPEX)", value=0.0, step=0.01, format="%.2f")

    st.markdown("##### Additional direct OPEX by vehicle type (excluding crew & CIT)")
    ov1, ov2 = st.columns(2)
    with ov1:
        soft_direct_opex = st.number_input("Soft vehicle direct OPEX / month", value=540.0, step=10.0)
    with ov2:
        armored_direct_opex = st.number_input("Armored vehicle direct OPEX / month", value=675.0, step=10.0)

    st.markdown("##### CIT insurance scaling (3 → 10 vehicles)")
    ci1, ci2, ci3 = st.columns(3)
    with ci1:
        cit_ins_total_3 = st.number_input("CIT insurance total @ 3 vehicles / year", value=20000.0, step=1000.0)
    with ci2:
        cit_ins_total_10 = st.number_input("CIT insurance total @ 10 vehicles / year", value=40000.0, step=1000.0)
    with ci3:
        st.caption("CIT per vehicle/month is interpolated automatically between 3 and max vehicles.")

    st.divider()
    st.subheader("Fixed monthly OPEX")

    f1, f2, f3, f4 = st.columns(4)
    with f1:
        office_rent = st.number_input("Office rent (monthly)", value=1500.0, step=50.0)
    with f2:
        utilities = st.number_input("Utilities & cleaning (monthly)", value=350.0, step=20.0)
    with f3:
        office_supplies = st.number_input("Office supplies & misc (monthly)", value=50.0, step=10.0)
    with f4:
        fixed_comms = st.number_input("Fixed comms (office, monthly)", value=50.0, step=10.0)

    st.divider()
    st.subheader("CAPEX / Initial investment")

    cpx1, cpx2, cpx3 = st.columns(3)
    with cpx1:
        soft_vehicle_cost = st.number_input("Soft-skin vehicle cost", value=40000.0, step=1000.0)
        armored_vehicle_cost = st.number_input("Armored vehicle cost", value=80000.0, step=1000.0)
    with cpx2:
        service_vehicle_cost = st.number_input("Service vehicle cost", value=10000.0, step=500.0)
        tech_fit_out = st.number_input("Tech & fit-out (initial vehicles)", value=7500.0, step=500.0)
    with cpx3:
        weapons_gear = st.number_input("Weapons & gear (initial teams)", value=21000.0, step=500.0)
        office_infra = st.number_input("Office infrastructure", value=22500.0, step=500.0)

    cpx4, cpx5, cpx6 = st.columns(3)
    with cpx4:
        security_upgrades = st.number_input("Security upgrades", value=2500.0, step=100.0)
    with cpx5:
        licensing_permits = st.number_input("Licensing & permits", value=500.0, step=100.0)
    with cpx6:
        recruit_training = st.number_input("Recruitment & training", value=2500.0, step=100.0)

    cpx7, cpx8 = st.columns(2)
    with cpx7:
        working_cap_reserve = st.number_input("Working capital reserve", value=50000.0, step=1000.0)
    with cpx8:
        prelaunch_wc = st.number_input("Pre-launch working capital (3–4 months)", value=30000.0, step=1000.0)

    st.markdown(
        "Initial investment is computed as: "
        "`(initial_soft * soft_vehicle_cost + initial_armored * armored_vehicle_cost "
        "+ service_vehicle_cost + tech_fit_out + weapons_gear + office_infra + "
        "security_upgrades + licensing_permits + recruit_training + "
        "working_cap_reserve + prelaunch_wc)`."
    )

    st.divider()
    st.subheader("Vehicle add schedule (months & type)")

    st.caption("Set month = 0 to ignore a row. Months are counted from start (1–{}).".format(int(projection_years * months_per_year)))

    sched_defaults = [
        (7, "Soft"),
        (13, "Soft"),
        (19, "Armored"),
        (25, "Soft"),
        (31, "Armored"),
        (37, "Soft"),
        (43, "Armored"),
    ]

    schedule = []
    total_months = int(projection_years * months_per_year)
    for i, (m_def, t_def) in enumerate(sched_defaults, start=1):
        col_m, col_t = st.columns(2)
        with col_m:
            m_val = st.number_input(
                f"Addition {i} – month",
                min_value=0,
                max_value=total_months,
                value=min(m_def, total_months),
                step=1,
                key=f"add_month_{i}",
            )
        with col_t:
            t_val = st.selectbox(
                f"Addition {i} – type",
                options=["Soft", "Armored"],
                index=0 if t_def == "Soft" else 1,
                key=f"add_type_{i}",
            )
        schedule.append({"month": m_val, "type": t_val})

# ---------- PACK PARAMETERS ----------

params = dict(
    start_year=int(start_year),
    projection_years=int(projection_years),
    months_per_year=int(months_per_year),
    initial_soft=int(initial_soft),
    initial_armored=int(initial_armored),
    max_vehicles=int(max_vehicles),
    std_rev_per_stop=float(std_rev_per_stop),
    working_days=int(working_days),
    stops_per_vehicle_base=int(stops_per_vehicle_base),
    rev_growth_per_year=float(rev_growth_per_year),
    cost_inflation_per_year=float(cost_inflation_per_year),
    share_standard=float(share_standard),
    share_monthly_contracts=float(share_contracts),
    share_privileged=float(share_privileged),
    share_atm_1_3=float(share_atm_1_3),
    share_atm_4_5=float(share_atm_4_5),
    crew_salary_per_guard=float(crew_salary_per_guard),
    crew_members_per_vehicle=int(crew_members_per_vehicle),
    dispatcher_salary=float(dispatcher_salary),
    supervisor_salary=float(supervisor_salary),
    manager_salary=float(manager_salary),
    assistant_salary=float(assistant_salary),
    bonus_pct_y12=float(bonus_pct_y12),
    bonus_extra_from_y3=float(bonus_extra_from_y3),
    fuel_per_vehicle=float(fuel_per_vehicle),
    maint_per_vehicle=float(maint_per_vehicle),
    comm_tracking_per_vehicle=float(comm_tracking_per_vehicle),
    motor_ins_per_vehicle_year=float(motor_ins_per_vehicle_year),
    workplace_ins_per_guard_year=float(workplace_ins_per_guard_year),
    soft_direct_opex=float(soft_direct_opex),
    armored_direct_opex=float(armored_direct_opex),
    cit_ins_total_3=float(cit_ins_total_3),
    cit_ins_total_10=float(cit_ins_total_10),
    office_rent=float(office_rent),
    utilities=float(utilities),
    office_supplies=float(office_supplies),
    fixed_comms=float(fixed_comms),
    soft_vehicle_cost=float(soft_vehicle_cost),
    armored_vehicle_cost=float(armored_vehicle_cost),
    service_vehicle_cost=float(service_vehicle_cost),
    tech_fit_out=float(tech_fit_out),
    weapons_gear=float(weapons_gear),
    office_infra=float(office_infra),
    security_upgrades=float(security_upgrades),
    licensing_permits=float(licensing_permits),
    recruit_training=float(recruit_training),
    working_cap_reserve=float(working_cap_reserve),
    prelaunch_wc=float(prelaunch_wc),
)

per_vehicle_rev_by_year = {
    1: float(rev_y1),
    2: float(rev_y2),
    3: float(rev_y3),
    4: float(rev_y4),
    5: float(rev_y5),
}

# Derived: initial investment total
initial_invest_total = (
    params["initial_soft"] * params["soft_vehicle_cost"]
    + params["initial_armored"] * params["armored_vehicle_cost"]
    + params["service_vehicle_cost"]
    + params["tech_fit_out"]
    + params["weapons_gear"]
    + params["office_infra"]
    + params["security_upgrades"]
    + params["licensing_permits"]
    + params["recruit_training"]
    + params["working_cap_reserve"]
    + params["prelaunch_wc"]
)

# ---------- CORE CALCULATION FUNCTIONS ----------

def compute_monthly_model(params, per_rev, schedule, initial_capex):
    mpy = params["months_per_year"]
    total_months = params["projection_years"] * mpy
    rows = []

    # Clean schedule: only valid additions
    clean_sched = [
        s for s in schedule
        if s["month"] is not None and s["month"] > 0 and s["month"] <= total_months
    ]

    def count_additions_up_to(month, vtype):
        return sum(1 for s in clean_sched if s["type"] == vtype and s["month"] <= month)

    def additions_in_month(month, vtype):
        return sum(1 for s in clean_sched if s["type"] == vtype and s["month"] == month)

    running_cum = -initial_capex

    for idx in range(1, total_months + 1):
        month_index = idx
        year_number = (idx - 1) // mpy + 1
        month_in_year = (idx - 1) % mpy + 1
        calendar_year = params["start_year"] + year_number - 1

        # Fleet sizes
        soft_veh = params["initial_soft"] + count_additions_up_to(idx, "Soft")
        armored_veh = params["initial_armored"] + count_additions_up_to(idx, "Armored")
        total_fleet = soft_veh + armored_veh

        # CIT insurance per vehicle per month
        if total_fleet <= 0:
            cit_per_vehicle = 0.0
        else:
            base = params["cit_ins_total_3"]
            top = params["cit_ins_total_10"]
            maxv = params["max_vehicles"]
            if total_fleet <= 3 or maxv <= 3:
                cit_total_year = base
            else:
                cit_total_year = base + (top - base) * ((total_fleet - 3) / (maxv - 3))
            cit_per_vehicle = cit_total_year / total_fleet / 12.0

        # Revenue per vehicle per month
        rev_per_vehicle = per_rev.get(year_number, per_rev[max(per_rev.keys())])
        # Optional growth after year 5
        extra_years = max(0, year_number - 5)
        if params["rev_growth_per_year"] != 0 and extra_years > 0:
            rev_per_vehicle = rev_per_vehicle * ((1 + params["rev_growth_per_year"]) ** extra_years)

        total_revenue = rev_per_vehicle * total_fleet

        # Bonus factors
        bonus_factor_y12 = 1 + params["bonus_pct_y12"]
        bonus_factor_y3plus = 1 + params["bonus_pct_y12"] + params["bonus_extra_from_y3"]
        bonus_factor = bonus_factor_y12 if year_number <= 2 else bonus_factor_y3plus

        # Crew payroll per vehicle
        base_crew_pay_per_vehicle = (
            params["crew_salary_per_guard"] * params["crew_members_per_vehicle"]
        )

        # Variable OPEX per vehicle (including crew & CIT + extra direct)
        soft_var_opex_per_vehicle = base_crew_pay_per_vehicle * bonus_factor + params["soft_direct_opex"] + cit_per_vehicle
        armored_var_opex_per_vehicle = base_crew_pay_per_vehicle * bonus_factor + params["armored_direct_opex"] + cit_per_vehicle

        # Total variable OPEX
        total_var_opex = soft_veh * soft_var_opex_per_vehicle + armored_veh * armored_var_opex_per_vehicle

        # Fixed OPEX
        base_fixed_opex = (
            params["office_rent"]
            + params["utilities"]
            + params["office_supplies"]
            + params["fixed_comms"]
        )
        base_mgmt_dispatch = (
            params["dispatcher_salary"]
            + params["supervisor_salary"]
            + params["manager_salary"]
        )
        extra_dispatcher = params["dispatcher_salary"] if year_number >= 4 else 0.0
        extra_assistant = params["assistant_salary"] if year_number >= 5 else 0.0

        fixed_opex = (
            base_fixed_opex
            + base_mgmt_dispatch * bonus_factor
            + extra_dispatcher
            + extra_assistant
        )

        # Total OPEX
        total_opex = total_var_opex + fixed_opex

        # Monthly CAPEX from vehicle additions
        soft_added = additions_in_month(idx, "Soft")
        armored_added = additions_in_month(idx, "Armored")
        capex_month = (
            soft_added * params["soft_vehicle_cost"]
            + armored_added * params["armored_vehicle_cost"]
        )

        # Net cash flow before CAPEX
        net_cash_flow = total_revenue - total_opex

        # Cumulative net (Dashboard logic): start from -initial_capex and then add (net - CAPEX)
        running_cum += net_cash_flow - capex_month

        rows.append(
            dict(
                Month_Index=month_index,
                Year_Number=year_number,
                Month_in_Year=month_in_year,
                Calendar_Year=calendar_year,
                Soft_Vehicles=soft_veh,
                Armored_Vehicles=armored_veh,
                Total_Fleet_Size=total_fleet,
                Revenue_per_Vehicle=rev_per_vehicle,
                Total_Revenue=total_revenue,
                CIT_insurance_per_Vehicle_per_Month=cit_per_vehicle,
                Soft_Var_OPEX_per_Vehicle=soft_var_opex_per_vehicle,
                Armored_Var_OPEX_per_Vehicle=armored_var_opex_per_vehicle,
                Fixed_OPEX_Total=fixed_opex,
                Total_OPEX=total_opex,
                Net_Cash_Flow=net_cash_flow,
                CAPEX_Vehicles=capex_month,
                Cumulative_Net_Cash=running_cum,
            )
        )

    df = pd.DataFrame(rows)
    return df

def compute_annual_model(df_monthly, initial_capex):
    g = df_monthly.groupby("Year_Number", as_index=False)
    annual = g.agg(
        Calendar_Year=("Calendar_Year", "first"),
        Avg_Fleet_Size=("Total_Fleet_Size", "mean"),
        Total_Revenue=("Total_Revenue", "sum"),
        Total_OPEX=("Total_OPEX", "sum"),
        Net_Before_CAPEX=("Net_Cash_Flow", "sum"),
        CAPEX_Vehicles=("CAPEX_Vehicles", "sum"),
    )
    annual["Net_After_CAPEX"] = annual["Net_Before_CAPEX"] - annual["CAPEX_Vehicles"]

    # Cumulative net after CAPEX, starting from -initial_capex
    cum_vals = []
    running = -initial_capex
    for _, row in annual.iterrows():
        running += row["Net_After_CAPEX"]
        cum_vals.append(running)
    annual["Cumulative_Net"] = cum_vals

    return annual

# ---------- RUN MODEL ----------

df_monthly = compute_monthly_model(params, per_vehicle_rev_by_year, schedule, initial_invest_total)
df_annual = compute_annual_model(df_monthly, initial_invest_total)

# ---------- CASH FLOWS TAB ----------

with tabs[1]:
    st.subheader("Monthly cash flow")

    st.dataframe(
        df_monthly[
            [
                "Month_Index",
                "Year_Number",
                "Month_in_Year",
                "Calendar_Year",
                "Soft_Vehicles",
                "Armored_Vehicles",
                "Total_Fleet_Size",
                "Total_Revenue",
                "Total_OPEX",
                "Net_Cash_Flow",
                "CAPEX_Vehicles",
                "Cumulative_Net_Cash",
            ]
        ],
        use_container_width=True,
        height=450,
    )

    st.markdown("#### Charts")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("**Fleet size over time**")
        st.line_chart(
            df_monthly.set_index("Month_Index")[
                ["Soft_Vehicles", "Armored_Vehicles", "Total_Fleet_Size"]
            ]
        )

        st.markdown("**Cumulative net cash flow**")
        st.line_chart(df_monthly.set_index("Month_Index")["Cumulative_Net_Cash"])

    with c2:
        st.markdown("**Revenue vs. total OPEX**")
        st.line_chart(
            df_monthly.set_index("Month_Index")[["Total_Revenue", "Total_OPEX"]]
        )

        st.markdown("**Monthly net cash flow**")
        st.bar_chart(df_monthly.set_index("Month_Index")["Net_Cash_Flow"])

    st.markdown("#### Annual cash flow summary")
    st.dataframe(
        df_annual[
            [
                "Year_Number",
                "Calendar_Year",
                "Avg_Fleet_Size",
                "Total_Revenue",
                "Total_OPEX",
                "Net_Before_CAPEX",
                "CAPEX_Vehicles",
                "Net_After_CAPEX",
                "Cumulative_Net",
            ]
        ],
        use_container_width=True,
    )

# ---------- DASHBOARD TAB ----------

with tabs[2]:
    st.subheader("Key KPIs")

    # Break-even month: first month where cumulative >= 0
    breakeven_row = df_monthly[df_monthly["Cumulative_Net_Cash"] >= 0].head(1)
    if not breakeven_row.empty:
        be_month_index = int(breakeven_row["Month_Index"].iloc[0])
        be_year_number = int(breakeven_row["Year_Number"].iloc[0])
        be_calendar_year = int(breakeven_row["Calendar_Year"].iloc[0])
    else:
        be_month_index = None
        be_year_number = None
        be_calendar_year = None

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.metric("Initial investment total (USD)", f"{initial_invest_total:,.0f}")

    with k2:
        y1 = df_annual[df_annual["Year_Number"] == 1]
        if not y1.empty:
            st.metric("Year 1 net after CAPEX", f"{y1['Net_After_CAPEX'].iloc[0]:,.0f}")
        else:
            st.metric("Year 1 net after CAPEX", "n/a")

    with k3:
        y5 = df_annual[df_annual["Year_Number"] == 5]
        if not y5.empty:
            st.metric("Year 5 net after CAPEX", f"{y5['Net_After_CAPEX'].iloc[0]:,.0f}")
        else:
            st.metric("Year 5 net after CAPEX", "n/a")

    with k4:
        if be_month_index is not None:
            st.metric(
                "Break-even month (cumulative ≥ 0)",
                f"Month {be_month_index} – Year {be_year_number} ({be_calendar_year})",
            )
        else:
            st.metric("Break-even month", "Not reached within horizon")

    st.markdown("---")
    st.markdown("#### Quick visuals")

    d1, d2 = st.columns(2)

    with d1:
        st.bar_chart(df_annual.set_index("Calendar_Year")["Net_After_CAPEX"])

    with d2:
        st.bar_chart(df_annual.set_index("Calendar_Year")["Total_Revenue"])

    st.caption(
        "All calculations follow the structure of the mixed soft-skin and armored Excel model "
        "(Inputs → Initial_Investment / Monthly_OPEX / Pricing → Cash_Flow_Monthly → Cash_Flow_Annual → Dashboard)."
    )
