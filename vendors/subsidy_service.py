# Indian Government Solar Subsidies & Schemes calculation service
# Real-time data: PM Surya Ghar: Muft Bijli Yojana (MNRE) aur Commercial Accelerated Depreciation (Section 32)

def calculate_government_incentive(capacity_kw: float, total_cost: float, connection_type: str = "Residential") -> dict:
    # Scheme details aur subsidy calculate karne ka main helper
    is_residential = (connection_type or "Residential").lower() == "residential"
    
    if is_residential:
        # PM Surya Ghar: Muft Bijli Yojana Central Financial Assistance (CFA) slabs
        # Slabs:
        # 1 kW: Rs. 30,000
        # 2 kW: Rs. 60,000 (Rs. 30,000/kW)
        # 3 kW: Rs. 78,000 (Rs. 60,000 for first 2 kW + Rs. 18,000 for 3rd kW)
        # > 3 kW: Maximum cap Rs. 78,000
        if capacity_kw <= 0:
            subsidy_amount = 0.0
        elif capacity_kw <= 1.0:
            subsidy_amount = round(capacity_kw * 30000.0, 2)
        elif capacity_kw <= 2.0:
            subsidy_amount = round(30000.0 + (capacity_kw - 1.0) * 30000.0, 2)
        elif capacity_kw <= 3.0:
            subsidy_amount = round(60000.0 + (capacity_kw - 2.0) * 18000.0, 2)
        else:
            # Maximum central financial assistance capped at 78,000
            subsidy_amount = 78000.0

        net_effective_cost = max(0.0, round(total_cost - subsidy_amount, 2))
        
        return {
            'scheme_type': 'Residential_Direct_Subsidy',
            'scheme_name': 'PM Surya Ghar: Muft Bijli Yojana',
            'governing_body': 'Ministry of New and Renewable Energy (MNRE), Govt. of India',
            'subsidy_amount': subsidy_amount,
            'net_effective_cost': net_effective_cost,
            'is_cash_subsidy': True,
            'disbursement_mode': 'Direct Benefit Transfer (DBT) directly into consumer bank account',
            'eligibility_badge': f"₹{subsidy_amount:,.0f} Govt Subsidy via DBT",
            'slab_summary': 'Up to ₹78,000 Direct Financial Assistance',
            'scheme_details': (
                "Under PM Surya Ghar: Muft Bijli Yojana, residential installations receive central assistance "
                "of ₹30,000 for 1 kW, ₹60,000 for 2 kW, and a maximum cap of ₹78,000 for 3 kW and above. "
                "Amount is credited directly to your registered bank account after DISCOM net-meter commissioning."
            ),
            'portal_url': 'https://pmsuryaghar.gov.in',
            'tax_benefit_amount': 0.0
        }
    else:
        # Commercial / Office / Industrial setup
        # Commercial properties do not receive direct cash subsidies under MNRE guidelines,
        # but they are entitled to 40% Accelerated Depreciation under Section 32 of Income Tax Act
        # plus 100% GST Input Tax Credit (ITC).
        
        # 40% Accelerated Depreciation tax benefit calculation (assuming ~25% corporate tax bracket)
        first_year_depreciation = round(total_cost * 0.40, 2)
        estimated_tax_savings = round(first_year_depreciation * 0.25, 2)
        gst_itc_savings = round(total_cost * 0.05, 2) # approx 5-12% GST credit
        net_effective_cost = max(0.0, round(total_cost - estimated_tax_savings - gst_itc_savings, 2))
        
        return {
            'scheme_type': 'Commercial_Tax_Incentive',
            'scheme_name': 'Accelerated Depreciation (Section 32) & GST Input Tax Credit',
            'governing_body': 'Ministry of Finance & MNRE, Govt. of India',
            'subsidy_amount': 0.0,
            'tax_benefit_amount': estimated_tax_savings,
            'gst_credit_amount': gst_itc_savings,
            'first_year_depreciation': first_year_depreciation,
            'net_effective_cost': net_effective_cost,
            'is_cash_subsidy': False,
            'disbursement_mode': 'Tax Deduction Write-Off (40% Year 1) & GST ITC',
            'eligibility_badge': f"₹{estimated_tax_savings:,.0f} Tax Savings (Sec 32)",
            'slab_summary': '40% Year-1 Tax Depreciation + Full GST Credit',
            'scheme_details': (
                "Central MNRE cash subsidies are legally reserved for residential buildings. "
                "Commercial solar investments qualify for 40% Accelerated Depreciation (Section 32 of IT Act) "
                "in Year 1, allowing substantial income tax write-offs plus 100% GST Input Tax Credit."
            ),
            'portal_url': 'https://mnre.gov.in',
        }
