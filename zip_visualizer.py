"""Small frontend to demonstrate the Zip-code behavior.

Information:
https://de.wikipedia.org/wiki/Postleitzahl_(Deutschland)

API: https://www.openplzapi.org/de/#__tabbed_4_2

Example: curl -X GET 'https://openplzapi.org/de/Localities?postalCode=13156' -H 'accept: text/json' | json_pp

"""

import streamlit as st

from src.zip import describe_zip, validate_zip

st.title("Zip visualizer")

zip_code = st.text_input("Zip code", placeholder="e.g. 87435")

if zip_code:
    if validate_zip(zip_code):
        st.success(f"Valid zip code: {zip_code}")
        if st.button("Look up city"):
            try:
                st.info(describe_zip(zip_code))
            except LookupError as error:
                st.warning(error)
    else:
        st.error("Something is not working with your entered zip code.")
