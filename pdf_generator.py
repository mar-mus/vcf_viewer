from fpdf import FPDF

class ContactPDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.cell(0, 10, 'VCF Contacts Export', 0, 1, 'C')
        self.ln(10)

    def contact_card(self, contact):
        # Helper to clean text for Latin-1 if needed, or just use a safe approach
        def clean(text):
            if not text: return "-"
            # fpdf2 with default fonts only supports Latin-1.
            # We try to encode to latin-1 and replace unknown characters with similar ones or '?'
            return str(text).encode('latin-1', 'replace').decode('latin-1')

        self.set_font('helvetica', 'B', 12)
        self.set_fill_color(240, 240, 240)
        name = clean(contact.get('Full Name', 'N/A'))
        self.cell(0, 10, f"Name: {name}", 1, 1, 'L', fill=True)
        
        self.set_font('helvetica', '', 10)
        org = clean(contact.get('Org'))
        self.cell(0, 8, f"Organization: {org}", 'LR', 1, 'L')
        title = clean(contact.get('Title'))
        self.cell(0, 8, f"Title: {title}", 'LR', 1, 'L')
        
        phones = ", ".join(contact.get('Phones', [])) if contact.get('Phones') else "-"
        self.cell(0, 8, f"Phones: {clean(phones)}", 'LR', 1, 'L')
        
        emails = ", ".join(contact.get('Emails', [])) if contact.get('Emails') else "-"
        self.cell(0, 8, f"Emails: {clean(emails)}", 'LR', 1, 'L')
        
        addresses = ", ".join(contact.get('Addresses', [])) if contact.get('Addresses') else "-"
        self.cell(0, 8, f"Address: {clean(addresses)}", 'LR', 1, 'L')
        
        note = contact.get('Note')
        if note:
            # Multi-line for notes
            self.multi_cell(0, 8, f"Note: {clean(note)}", 'LRB', 'L')
        else:
            self.cell(0, 8, "Note: -", 'LRB', 1, 'L')
            
        self.ln(5)

def generate_contacts_pdf(contacts):
    pdf = ContactPDF()
    pdf.add_page()
    
    for contact in contacts:
        # Check if we need a new page (rough estimate of card height)
        if pdf.get_y() > 230:
            pdf.add_page()
        pdf.contact_card(contact)
        
    return bytes(pdf.output())
