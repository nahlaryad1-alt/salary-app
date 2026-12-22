import pandas as pd
import streamlit as st

st.set_page_config(page_title="حاسبة رواتب الموظفين", page_icon="💼")

# اتجاه الصفحة من اليمين لليسار
st.markdown(
    "<style>.stApp{direction:rtl;text-align:right}</style>",
    unsafe_allow_html=True,
)

st.title("💼 حاسبة رواتب الموظفين")
st.caption("أضف الموظفين لتحسب الراتب الصافي لكل واحد وإجمالي الرواتب. المبالغ بالدينار الأردني.")

# الإعدادات العامة
with st.sidebar:
    st.header("الإعدادات")
    ss_rate = st.number_input("نسبة الضمان الاجتماعي على الموظف (%)", 0.0, 100.0, 7.5, 0.1)
    ot_mult = st.number_input("معامل الساعة الإضافية", 1.0, 5.0, 1.25, 0.05)
    month_hours = st.number_input("ساعات العمل الشهرية", 1, 400, 208)

# قائمة الموظفين تُحفظ طول ما الجلسة مفتوحة
if "employees" not in st.session_state:
    st.session_state.employees = []

# نموذج إضافة موظف
with st.form("add_form", clear_on_submit=True):
    name = st.text_input("اسم الموظف")
    col1, col2 = st.columns(2)
    base = col1.number_input("الراتب الأساسي", min_value=0.0, step=10.0)
    allowances = col2.number_input("البدلات", min_value=0.0, step=5.0)
    overtime_hours = col1.number_input("ساعات إضافية", min_value=0.0, step=0.5)
    deductions = col2.number_input("خصومات أخرى", min_value=0.0, step=1.0)
    submitted = st.form_submit_button("إضافة الموظف")

if submitted:
    if not name.strip() or base <= 0:
        st.error("اكتب اسم الموظف وراتبًا أساسيًا أكبر من صفر.")
    else:
        st.session_state.employees.append(
            {
                "name": name.strip(),
                "base": base,
                "allowances": allowances,
                "overtime_hours": overtime_hours,
                "deductions": deductions,
            }
        )
        st.success(f"تمت إضافة {name.strip()}.")


def calculate(emp):
    hourly = emp["base"] / month_hours
    overtime = hourly * ot_mult * emp["overtime_hours"]
    social = (emp["base"] + emp["allowances"]) * ss_rate / 100
    net = emp["base"] + emp["allowances"] + overtime - social - emp["deductions"]
    return overtime, social, net


employees = st.session_state.employees

if not employees:
    st.info("لم تضف أي موظف بعد.")
else:
    rows = []
    for emp in employees:
        overtime, social, net = calculate(emp)
        rows.append(
            {
                "الموظف": emp["name"],
                "الأساسي": emp["base"],
                "البدلات": emp["allowances"],
                "الإضافي": round(overtime, 2),
                "الضمان": round(social, 2),
                "خصومات": emp["deductions"],
                "الصافي": round(net, 2),
            }
        )
    df = pd.DataFrame(rows)

    st.metric(f"إجمالي الرواتب الصافية لـ {len(df)} موظف", f"{df['الصافي'].sum():,.2f}")
    st.dataframe(df, use_container_width=True, hide_index=True)

    # تحميل الكشف كملف CSV يفتح في إكسل
    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("تحميل الكشف (CSV)", csv, "salaries.csv", "text/csv")

    # حذف موظف
    to_delete = st.selectbox("حذف موظف", ["—"] + [e["name"] for e in employees])
    if to_delete != "—" and st.button("حذف"):
        idx = [e["name"] for e in employees].index(to_delete)
        st.session_state.employees.pop(idx)
        st.rerun()
