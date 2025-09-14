import streamlit as st
from schedule_generator import parse_chosen_input, generate_weekly_schedule, kategori1_subjects, subject_options

st.set_page_config(page_title="📚 Penjana Jadual Ulang Kaji", layout="wide")

st.title("📚 Penjana Jadual Ulang Kaji")
st.markdown("Masukkan maklumat di bawah untuk menjana jadual ulang kaji mingguan anda.")

# Pilihan kategori
kategori = st.radio(
    "Pilih kategori murid:",
    [1, 2, 3],
    format_func=lambda x: {1: "Tingkatan 1-3", 2: "Sastera", 3: "Sains"}[x]
)

if kategori == 1:
    subjects = kategori1_subjects.copy()
    st.success("Kategori 1 dipilih. Subjek automatik dimasukkan.")
    st.write(subjects)
else:
    st.subheader("Pilih Subjek")
    st.caption("Anda boleh pilih dari senarai atau taip manual (pisahkan dengan koma).")
    input_subjek = st.text_input("Masukkan subjek:", "")
    if st.button("✔️ Sahkan subjek"):
        subjects = parse_chosen_input(input_subjek)
        if subjects:
            st.success(f"Subjek terpilih: {', '.join(subjects)}")
        else:
            st.error("Tiada subjek sah dipilih. Cuba lagi.")
    else:
        subjects = []

# Hanya teruskan jika subjek ada
if subjects:
    st.subheader("Masukkan Tahap Kesukaran (1 = mudah, 5 = sangat susah)")
    difficulties = {}
    cols = st.columns(len(subjects))
    for i, s in enumerate(subjects):
        with cols[i]:
            difficulties[s] = st.number_input(s, 1, 5, 3)

    st.subheader("Tetapan Jadual")
    daily_hours = st.number_input("Jumlah jam belajar sehari:", min_value=0.5, value=3.0, step=0.5)
    subjects_per_day = st.number_input("Bilangan subjek maksimum sehari:", min_value=1, value=3, step=1)

    if st.button("📅 Jana Jadual Mingguan"):
        plan = generate_weekly_schedule(subjects, difficulties, daily_hours, subjects_per_day)
        st.success("Jadual berjaya dijana!")

        for day, info in plan.items():
            st.markdown(f"### {day}")
            for subj, v in info.items():
                st.write(f"- **{subj}**: {v['minutes']} min ({v['hours']} jam)")
