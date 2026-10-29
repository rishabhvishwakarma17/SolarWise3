import os
import pymupdf

def create_sample_bill_pdf():
    # Dynamically resolve directory relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(script_dir, exist_ok=True)
    pdf_path = os.path.join(script_dir, "sample_electricity_bill.pdf")

    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842) # A4 size

    # Insert text and structured bill layout for Indian DISCOM power statement
    lines = [
        "METROPOLITAN ELECTRICITY DISTRIBUTION COMPANY (DISCOM)",
        "Monthly Residential Power & Energy Statement",
        "============================================================",
        "Consumer Account Number (CA): 1029-4820-91",
        "Consumer Name: Piyush Sharma",
        "Service Address: 42 Palm Creek Enclave, New Delhi, India",
        "Tariff Category: Residential Domestic (LT-1)",
        "Billing Period: 01-Oct-2026 to 31-Oct-2026 (30 Days)",
        "Meter Number: DISCOM-DL-772910",
        "",
        "METER READING SUMMARY:",
        "------------------------------------------------------------",
        "Previous Meter Reading:  14,210 kWh",
        "Current Meter Reading:   14,750 kWh",
        "Units Consumed:          540 kWh",
        "Total Consumption:       540 kWh / Units",
        "Sanctioned Load:         5.0 kW",
        "------------------------------------------------------------",
        "Energy Charges (540 Units @ Slabs):   Rs. 3,840.00",
        "Fixed Demand Charge (5 kW):           Rs. 250.00",
        "Fuel Surcharge Adjustment (FSA):      Rs. 120.00",
        "State Electricity Duty / Cess:        Rs. 180.00",
        "------------------------------------------------------------",
        "Total Amount Due: Rs. 4390.00",
        "Net Amount Payable by Due Date: Rs. 4390.00",
        "Due Date: 15-Nov-2026",
        "",
        "Save up to 90% on this electric bill with a Grid-Connected Rooftop Solar Installation under PM Surya Ghar Scheme."
    ]

    y = 50
    for line in lines:
        page.insert_text((50, y), line, fontsize=11)
        y += 20

    doc.save(pdf_path)
    doc.close()
    print(f"Sample electricity bill generated at: {pdf_path}")

if __name__ == '__main__':
    create_sample_bill_pdf()
