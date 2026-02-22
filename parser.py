import vobject
import pandas as pd
from io import StringIO

def parse_vcf_content(content):
    """Parses VCF content and returns a list of contact dictionaries."""
    contacts = []
    vcf_iter = vobject.readComponents(content)
    
    for vcard in vcf_iter:
        contact = {
            'Full Name': getattr(vcard, 'fn', None),
            'Name': getattr(vcard, 'n', None),
            'Phones': [],
            'Emails': [],
            'Addresses': [],
            'Org': getattr(vcard, 'org', None),
            'Title': getattr(vcard, 'title', None),
            'Note': getattr(vcard, 'note', None),
            'URL': getattr(vcard, 'url', None),
        }
        
        # Clean up basic fields
        if contact['Full Name']:
            contact['Full Name'] = contact['Full Name'].value
        if contact['Name']:
            contact['Name'] = str(contact['Name'].value)
        if contact['Org']:
            contact['Org'] = ", ".join(contact['Org'].value)
        if contact['Title']:
            contact['Title'] = contact['Title'].value
        if contact['Note']:
            contact['Note'] = contact['Note'].value
        if contact['URL']:
            contact['URL'] = contact['URL'].value

        # Extract Phones
        if hasattr(vcard, 'tel_list'):
            for tel in vcard.tel_list:
                type_str = ",".join(tel.params.get('TYPE', []))
                contact['Phones'].append(f"{type_str}: {tel.value}" if type_str else tel.value)
        
        # Extract Emails
        if hasattr(vcard, 'email_list'):
            for email in vcard.email_list:
                type_str = ",".join(email.params.get('TYPE', []))
                contact['Emails'].append(f"{type_str}: {email.value}" if type_str else email.value)

        # Extract Addresses
        if hasattr(vcard, 'adr_list'):
            for adr in vcard.adr_list:
                # vobject address value has attributes: street, city, region, code, country
                val = adr.value
                addr_parts = [val.street, val.city, val.region, val.code, val.country]
                full_addr = ", ".join([p for p in addr_parts if p])
                if full_addr:
                    contact['Addresses'].append(full_addr)

        contacts.append(contact)
    
    return contacts

def contacts_to_dataframe(contacts):
    """Converts list of contact dicts to a flat DataFrame for display."""
    flat_contacts = []
    for c in contacts:
        flat_contacts.append({
            'Full Name': c['Full Name'] or 'Unknown',
            'Phones': "; ".join(c['Phones']),
            'Emails': "; ".join(c['Emails']),
            'Organization': c['Org'] or '',
            'Title': c['Title'] or '',
            'Address': c['Addresses'][0] if c['Addresses'] else '',
            'Note': c['Note'] or ''
        })
    return pd.DataFrame(flat_contacts)
