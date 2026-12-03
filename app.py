with tab3:
    if not st.session_state.expenses:
        st.info("No expenses to edit or export yet.")
    else:
        search = st.text_input("🔍 Search expenses", placeholder="Type an item or category...")
        if search:
            matches = [
                e for e in st.session_state.expenses
                if search.lower() in e["Item"].lower() or search.lower() in e["Category"].lower()
            ]
            st.dataframe(matches, use_container_width=True, hide_index=True)
        else:
            st.caption("Double-click any cell to edit it, or select rows and press Delete.")
            edited = st.data_editor(
                st.session_state.expenses,
                num_rows="dynamic",
                use_container_width=True,
            )
            if edited != st.session_state.expenses:
                st.session_state.expenses = edited
                st.rerun()

        csv_lines = ["Item,Category,Amount"]
        for e in st.session_state.expenses:
            amt = float(e.get("Amount") or 0)
            csv_lines.append(f"{e.get('Item', '')},{e.get('Category', '')},{amt:.2f}")
        csv_data = "\n".join(csv_lines)

        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                label="⬇️ Download CSV",
                data=csv_data,
                file_name="expenses.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with c2:
            if st.button("🗑️ Clear All", use_container_width=True):
                st.session_state.expenses = []
                st.rerun()
