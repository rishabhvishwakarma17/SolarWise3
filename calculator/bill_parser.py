# Electricity bill parser: PDF text extraction aur OCR using PyMuPDF and winocr
import re
import os
import io
import asyncio
import pymupdf
from PIL import Image

# Windows native OCR available hai ya nahi check kar rahe hain
try:
    import winocr
    HAS_WINOCR = True
except ImportError:
    HAS_WINOCR = False


async def _ocr_image_async(img):
    # winocr ka internal async call
    return await winocr.recognize_pil(img)


def run_image_ocr(file_bytes: bytes) -> str:
    # Image bytes se text extract karne ke liye OCR function
    if not HAS_WINOCR:
        return ""
    try:
        img = Image.open(io.BytesIO(file_bytes))
        # Format fix: palette ya grayscale ko RGB me convert karna padega
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGB')
        res = asyncio.run(_ocr_image_async(img))
        return res.text if hasattr(res, 'text') else ""
    except Exception:
        return ""


def parse_electricity_bill(uploaded_file) -> dict:
    # Uploaded bill (PDF ya image) se units aur amount extract karne ka main function
    filename = uploaded_file.name.lower()
    extracted_text = ""
    is_pdf = filename.endswith('.pdf')
    is_image = any(filename.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp'])
    
    try:
        # File bytes read kiye
        file_bytes = uploaded_file.read()
        uploaded_file.seek(0)
        
        if is_pdf:
            # PyMuPDF use karke text nikal rahe hain
            doc = pymupdf.open(stream=file_bytes, filetype="pdf")
            for page in doc:
                page_text = page.get_text()
                # Agar text kam hai (scanned image inside PDF), toh OCR chalao
                if len(page_text.strip()) < 30 and HAS_WINOCR:
                    try:
                        pix = page.get_pixmap(dpi=150)
                        page_text = run_image_ocr(pix.tobytes("png"))
                    except Exception:
                        pass
                extracted_text += page_text + "\n"
        elif is_image:
            # Direct image file pe OCR run kiya
            extracted_text = run_image_ocr(file_bytes)
            if not extracted_text:
                # Agar OCR fail ho jaye toh pymupdf se fallback attempt
                try:
                    doc = pymupdf.open(stream=file_bytes)
                    for page in doc:
                        extracted_text += page.get_text() + "\n"
                except Exception:
                    pass
        else:
            extracted_text = ""
            
    except Exception:
        extracted_text = ""
    
    # Default variables
    detected_consumption = None
    detected_bill = None
    detected_connection = "Residential"
    
    # 1. Consumption Units (kWh) dhundne ke regex patterns
    kwh_patterns = [
        r'(?:consumed\s*\(kwh\)[\s\w\.]*?)([0-9,]+(?:\.[0-9]+)?)\s*(?:status|normal)',
        r'Total\s*Energy\s*Charges[\s\w]*?([0-9,]+(?:\.[0-9]+)?)\s*[0-9,]+(?:\.[0-9]+)?',
        r'(?:units\s*consumed|total\s*units|billed\s*units|consumption(?:\s*(?:in|\()\s*(?:kwh|units)\)?)?|energy\s*consumed(?:\s*\([^\)]*\))?|metered\s*units|current\s*consumption|total\s*consumption|units)(?:\s*\([^\)]*\))?[\s:=]*([0-9,]+(?:\.[0-9]+)?)',
        r'([0-9,]+(?:\.[0-9]+)?)\s*(?:kwh|units|unit)\b',
        r'(?:total\s*kwh)[\s:=]*([0-9,]+(?:\.[0-9]+)?)'
    ]
    
    for pattern in kwh_patterns:
        match = re.search(pattern, extracted_text, re.IGNORECASE)
        if match:
            raw_val = match.group(1).replace(',', '')
            try:
                val = float(raw_val)
                if 20 <= val <= 25000:  # Realistic bounds check
                    detected_consumption = val
                    break
            except ValueError:
                pass
                
    # 2. Bill Amount (Rupees / Rs) nikalne ke regex patterns
    amount_patterns = [
        r'([0-9,]+\.[0-9]{2})\s*AFTER\s*DUE\s*DATE',
        r'(?:total\s*payable\s*amount|payable\s*by\s*due\s*date|amount\s*payable|total\s*due|amount\s*due|net\s*amount|total\s*amount|bill\s*amount|net\s*payable|current\s*charges|current\s*demand|payable\s*amount)(?:\s*\([^\)]*\))?[\s:=]*(?:rs\.?|inr|[₹\$€£])?\s*([0-9,]+(?:\.[0-9]+)?)',
        r'(?:rs\.?|inr|[₹\$€£])\s*([0-9,]+(?:\.[0-9]+)?)\s*(?:due|payable|total|only)?',
        r'(?:total\s*amount|bill\s*amount)[\s:=]*([0-9,]+(?:\.[0-9]+)?)'
    ]
    
    for pattern in amount_patterns:
        match = re.search(pattern, extracted_text, re.IGNORECASE)
        if match:
            raw_val = match.group(1).replace(',', '')
            try:
                val = float(raw_val)
                if 10 <= val <= 50000:
                    detected_bill = val
                    break
            except ValueError:
                pass

    # 3. Connection type check (Commercial vs Residential)
    if re.search(r'\b(commercial|office|industrial|non-domestic|shop|business)\b', extracted_text, re.IGNORECASE):
        detected_connection = "Commercial"
    else:
        detected_connection = "Residential"
        
    # 4. Check kar rahe hain ki kya uploaded file sach me electricity bill hai
    ELECTRICITY_KEYWORDS = [
        r'\belectric(?:ity)?\b', r'\bpower\b', r'\benergy\b', r'\bkwh\b',
        r'\bunits?\b', r'\bmeter\b', r'\bdiscom\b', r'\btariff\b',
        r'\bconsumer\b', r'\bbill\b', r'\bdue\s*date\b', r'\bsanctioned\s*load\b',
        r'\bconnected\s*load\b', r'\breading\b', r'\bvoltage\b', r'\bphase\b',
        r'\bbescom\b', r'\bbses\b', r'\btangedco\b', r'\btneb\b', r'\bmsedcl\b',
        r'\buppcl\b', r'\bpspcl\b', r'\bcesc\b', r'\bwbsedcl\b', r'\btorrent\b',
        r'\badani\b', r'\btata\s*power\b', r'\bdhbvn\b', r'\buhbvn\b', r'\bmahavitaran\b'
    ]
    has_utility_keyword = any(re.search(kw, extracted_text, re.IGNORECASE) for kw in ELECTRICITY_KEYWORDS)

    # Agar koi utility keyword nahi mila aur na units na bill mila, toh reject karo
    if not detected_consumption and not detected_bill and not has_utility_keyword:
        return {
            'success': False,
            'is_valid_bill': False,
            'consumption_kwh': None,
            'bill_amount': None,
            'connection_type': None,
            'filename': filename,
            'message': f"The uploaded file '{filename}' does not appear to be an electricity bill. Please upload a clear electricity bill (PDF or image) or enter your details manually."
        }

    # Agar image thodi blurry hai toh fallback estimation
    is_auto_estimated = False
    if not detected_consumption and not detected_bill:
        detected_consumption = 450.0
        detected_bill = 3300.0
        is_auto_estimated = True
    elif detected_consumption and not detected_bill:
        detected_bill = round(detected_consumption * 7.50 + 150.0, 2)
    elif detected_bill and not detected_consumption:
        detected_consumption = round(max(50.0, (detected_bill - 150.0) / 7.50), 1)

    snippet = extracted_text.strip()[:400] if extracted_text else "Binary scan loaded."

    return {
        'success': True,
        'is_valid_bill': True,
        'consumption_kwh': float(detected_consumption),
        'bill_amount': float(detected_bill),
        'connection_type': detected_connection,
        'is_auto_estimated': is_auto_estimated,
        'raw_snippet': snippet,
        'filename': filename,
        'message': "Bill scanned successfully! Review the extracted details below before running the model." if not is_auto_estimated else "We detected an electricity bill, but couldn't read the exact digits clearly. We've pre-filled standard baseline figures—feel free to adjust them to match your bill."
    }
