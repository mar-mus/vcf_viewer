import streamlit as st
import pandas as pd
import socket
from parser import parse_vcf_content, contacts_to_dataframe
from pdf_generator import generate_contacts_pdf
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from geopy.exc import GeocoderServiceError

st.set_page_config(page_title="VCF Contact Viewer", layout="wide")

@st.cache_data(ttl=60)
def is_online():
    """Check if the computer has internet access."""
    try:
        # Try to connect to a reliable DNS server (Google)
        socket.setdefaulttimeout(2)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
        return True
    except socket.error:
        return False

st.title("📇 VCF Contact Viewer")
st.markdown("Upload one or more `.vcf` files to view and search your contacts.")

# Initialize session state for navigation
if 'contact_index' not in st.session_state:
    st.session_state.contact_index = 0

uploaded_files = st.file_uploader("Choose VCF files", type=['vcf'], accept_multiple_files=True)

@st.cache_data
def get_all_contacts(files):
    all_contacts = []
    for uploaded_file in files:
        try:
            content = uploaded_file.getvalue().decode("utf-8")
            all_contacts.extend(parse_vcf_content(content))
        except Exception as e:
            st.error(f"Error reading {uploaded_file.name}: {e}")
    return all_contacts

if uploaded_files:
    contacts = get_all_contacts(uploaded_files)
    df = contacts_to_dataframe(contacts)
    
    # Sidebar Search
    st.sidebar.header("Search & Filter")
    search_term = st.sidebar.text_input("Search by name, email or phone")
    
    if search_term:
        mask = df.apply(lambda row: row.astype(str).str.contains(search_term, case=False).any(), axis=1)
        filtered_df = df[mask]
        # Reset index if search changes to avoid out of bounds
        filtered_contacts = [contacts[i] for i in filtered_df.index]
    else:
        filtered_df = df
        filtered_contacts = contacts

    st.subheader(f"Contacts ({len(filtered_df)})")
    
    # Display Dataframe
    st.dataframe(filtered_df, use_container_width=True)

    # Export options
    st.subheader("Export Data")
    col_csv, col_pdf = st.columns(2)
    
    with col_csv:
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button("Download as CSV", csv, "contacts.csv", "text/csv", use_container_width=True)
    
    with col_pdf:
        try:
            pdf_data = generate_contacts_pdf(filtered_contacts)
            st.download_button("Download as PDF (Cards)", pdf_data, "contacts.pdf", "application/pdf", use_container_width=True)
        except Exception as e:
            st.error(f"Błąd generowania PDF: {e}")
            st.info("Wskazówka: Niektóre znaki specjalne mogą nie być obsługiwane w eksporcie PDF.")

    # Detailed View & Map with Navigation
    st.divider()
    st.subheader("Contact Details & Map")
    
    if filtered_contacts:
        # Navigation buttons
        # Navigation buttons centered and closer together
        _, col_nav, _ = st.columns([1, 2, 1])
        with col_nav:
            col_prev, col_info, col_next = st.columns([1, 2, 1])
            
            # Ensure index is within bounds
            if st.session_state.contact_index >= len(filtered_contacts):
                st.session_state.contact_index = 0
                
            with col_prev:
                if st.button("⬅️ Previous", use_container_width=True):
                    st.session_state.contact_index = (st.session_state.contact_index - 1) % len(filtered_contacts)
            
            with col_next:
                if st.button("Next ➡️", use_container_width=True):
                    st.session_state.contact_index = (st.session_state.contact_index + 1) % len(filtered_contacts)
            
            with col_info:
                st.markdown(f"<div style='text-align: center; padding-top: 5px;'><b>{st.session_state.contact_index + 1}</b> / {len(filtered_contacts)}</div>", unsafe_allow_html=True)

        # Select contact based on index
        contact_details = filtered_contacts[st.session_state.contact_index]
        
        if contact_details:
            c1, c2 = st.columns([1, 1])
            with c1:
                st.markdown(f"### {contact_details['Full Name'] or 'No Name'}")
                st.write(f"**Organization:** {contact_details['Org'] or '-'}")
                st.write(f"**Title:** {contact_details['Title'] or '-'}")
                st.write(f"**Phones:** {', '.join(contact_details['Phones']) if contact_details['Phones'] else '-'}")
                st.write(f"**Emails:** {', '.join(contact_details['Emails']) if contact_details['Emails'] else '-'}")
                st.write(f"**Note:** {contact_details['Note'] or '-'}")
                
                addresses = contact_details['Addresses']
                if addresses:
                    st.write(f"**Address:** {addresses[0]}")
            
            with c2:
                if addresses:
                    if is_online():
                        st.info(f"Locating: {addresses[0]}")
                        try:
                            geolocator = Nominatim(user_agent="vcf_viewer_app")
                            geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)
                            location = geocode(addresses[0])
                            
                            if location:
                                map_data = pd.DataFrame({'lat': [location.latitude], 'lon': [location.longitude]})
                                st.map(map_data)
                            else:
                                st.warning("Could not find location on map.")
                        except GeocoderServiceError:
                            st.error("Brak sieci lub błąd usługi map.")
                        except Exception as e:
                            st.error(f"Map error: {e}")
                    else:
                        st.warning("🌐 Brak sieci - mapa niedostępna")
                        st.info(f"Adres: {addresses[0]}")
                else:
                    st.write("No address available for this contact.")
    else:
        st.write("No contacts found.")
else:
    st.info("Please upload VCF files to begin.")
