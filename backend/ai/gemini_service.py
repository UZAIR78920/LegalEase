"""
Gemini-2.5-flash AI Service
Builds prompts and calls the Gemini API to generate Indian-standard legal document text.
AI generates text ONLY – file generation is handled by document_generation/ modules.

Compatible with google-generativeai >= 0.4.x and 0.8.x
"""

import os
import textwrap
from typing import Dict, Any
from dotenv import load_dotenv

# Load .env so that os.getenv works even if called before main.py loads it
load_dotenv()

import google.generativeai as genai


def _configure_genai():
    """Configure Gemini with the API key from environment."""
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not configured. Please add it to your .env file."
        )
    genai.configure(api_key=api_key)
    return api_key


def _get_model():
    """Return a configured Gemini-2.5-flash GenerativeModel instance."""
    _configure_genai()

    system_prompt = textwrap.dedent("""
        You are a senior Indian legal document drafting expert with 20+ years of experience.
        You draft professional legal documents compliant with Indian laws including:
        - The Indian Contract Act, 1872
        - The Transfer of Property Act, 1882
        - The Indian Partnership Act, 1932
        - The Companies Act, 2013
        - The Specific Relief Act, 1963
        - Applicable Labour Laws (Industrial Disputes Act, Shops & Establishments Acts)

        Drafting standards:
        - Use formal legal language appropriate for Indian courts and businesses
        - Use INR (Rs.) for all monetary references
        - Reference Indian jurisdictions, courts, and dispute resolution mechanisms
        - Include proper "Whereas" recitals and "Now Therefore" operative clauses
        - Number all clauses hierarchically: 1., 1.1, 1.1.1 etc.
        - ALWAYS include: Title, Parties, Recitals, Definitions, Main Clauses, Termination,
          Dispute Resolution (arbitration under Arbitration and Conciliation Act 1996),
          Governing Law (Indian law), Jurisdiction, Signature Block
        - Output clean structured text ONLY with no markdown formatting symbols
    """).strip()

    # Build generation config as dict (works across all versions)
    generation_config = {
        "temperature": 0.3,
        "top_p": 0.85,
        "top_k": 40,
        "max_output_tokens": 8192,
    }

    # Safety settings list format (works across major versions)
    safety_settings = [
        {
            "category": "HARM_CATEGORY_HARASSMENT",
            "threshold": "BLOCK_MEDIUM_AND_ABOVE",
        },
        {
            "category": "HARM_CATEGORY_HATE_SPEECH",
            "threshold": "BLOCK_MEDIUM_AND_ABOVE",
        },
        {
            "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
            "threshold": "BLOCK_MEDIUM_AND_ABOVE",
        },
        {
            "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
            "threshold": "BLOCK_MEDIUM_AND_ABOVE",
        },
    ]

    try:
        # Try with system_instruction (supported in >= 0.5.x)
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            generation_config=generation_config,
            safety_settings=safety_settings,
            system_instruction=system_prompt,
        )
    except TypeError:
        # Fallback for older versions that don't support system_instruction
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            generation_config=generation_config,
            safety_settings=safety_settings,
        )

    return model


# ── Prompt builders ────────────────────────────────────────────────────────────

def _build_employment_prompt(data: dict) -> str:
    benefits = data.get("additional_benefits") or "None specified"
    dept = data.get("department") or "Not specified"
    return textwrap.dedent(f"""
        You are a senior Indian legal expert. Draft a complete, professional Employment Contract
        compliant with Indian labour laws including the Shops and Establishments Act,
        the Payment of Wages Act, and the Contract Labour (Regulation and Abolition) Act.

        PARTIES:
        Employer: {data.get('employer_name', '')}, {data.get('employer_address', '')}
        Employee: {data.get('employee_name', '')}, {data.get('employee_address', '')}

        EMPLOYMENT DETAILS:
        - Job Title / Designation: {data.get('job_title', '')}
        - Department: {dept}
        - Place of Work: {data.get('place_of_work', '')}
        - Date of Joining: {data.get('start_date', '')}
        - Monthly Gross Salary: Rs. {float(data.get('monthly_salary', 0)):,.2f}
        - Probation Period: {data.get('probation_period_months', 6)} months
        - Notice Period: {data.get('notice_period_days', 30)} days
        - Working Hours: {data.get('working_hours_per_week', 40)} hours per week
        - Additional Benefits: {benefits}
        - Post-Employment Non-Compete: {data.get('non_compete_period_months', 12)} months
        - Jurisdiction: {data.get('jurisdiction', 'Maharashtra')}, India

        Generate all clauses:
        1. Title and Date
        2. Parties
        3. Recitals
        4. Definitions
        5. Appointment and Designation
        6. Duties and Responsibilities
        7. Place of Work and Working Hours
        8. Remuneration and Benefits
        9. Probation Period
        10. Leave Entitlement (as per Applicable Laws)
        11. Confidentiality and Non-Disclosure
        12. Non-Compete and Non-Solicitation
        13. Intellectual Property
        14. Code of Conduct and Policies
        15. Termination
        16. Dispute Resolution (Arbitration under Arbitration and Conciliation Act, 1996)
        17. Governing Law
        18. Jurisdiction
        19. Entire Agreement
        20. Signature Block

        Output complete professional legal text only. Number clauses hierarchically.
    """).strip()


def _build_nda_prompt(data: dict) -> str:
    exclusions = data.get("exclusions") or "None specified"
    return textwrap.dedent(f"""
        You are a senior Indian legal expert. Draft a complete, professional Non-Disclosure Agreement
        compliant with the Indian Contract Act, 1872 and the Information Technology Act, 2000.

        PARTIES:
        Disclosing Party: {data.get('disclosing_party_name', '')}, {data.get('disclosing_party_address', '')}
        Receiving Party: {data.get('receiving_party_name', '')}, {data.get('receiving_party_address', '')}

        NDA DETAILS:
        - Purpose: {data.get('purpose', '')}
        - Effective Date: {data.get('effective_date', '')}
        - Duration: {data.get('duration_years', 2)} years
        - Confidential Information: {data.get('confidential_information_description', '')}
        - Exclusions: {exclusions}
        - Jurisdiction: {data.get('jurisdiction', 'Delhi')}, India

        Generate all clauses:
        1. Title and Date
        2. Parties
        3. Recitals
        4. Definitions (Confidential Information, Permitted Purpose)
        5. Obligations of Receiving Party
        6. Standard of Care
        7. Exclusions from Confidentiality
        8. Permitted Disclosures
        9. Intellectual Property Rights
        10. Return or Destruction of Information
        11. Breach and Remedies
        12. Term and Termination
        13. Injunctive Relief
        14. Dispute Resolution (Arbitration under Arbitration and Conciliation Act, 1996)
        15. Governing Law
        16. Jurisdiction
        17. Entire Agreement
        18. Signature Block

        Output complete professional legal text only. Number clauses hierarchically.
    """).strip()


def _build_lease_prompt(data: dict) -> str:
    maintenance = data.get("maintenance_responsibility") or "Tenant for minor repairs, Landlord for major repairs"
    permitted = data.get("permitted_use") or "Residential"
    return textwrap.dedent(f"""
        You are a senior Indian legal expert. Draft a complete, professional Lease/Rent Agreement
        compliant with the Transfer of Property Act, 1882, Registration Act, 1908, and applicable
        State Rent Control Act.

        PARTIES:
        Landlord: {data.get('landlord_name', '')}, {data.get('landlord_address', '')}
        Tenant: {data.get('tenant_name', '')}, {data.get('tenant_address', '')}

        PROPERTY AND LEASE DETAILS:
        - Property Address: {data.get('property_address', '')}
        - Property Description: {data.get('property_description', '')}
        - Permitted Use: {permitted}
        - Monthly Rent: Rs. {float(data.get('monthly_rent', 0)):,.2f}
        - Security Deposit: Rs. {float(data.get('security_deposit', 0)):,.2f}
        - Lease Commencement: {data.get('lease_start_date', '')}
        - Lease Duration: {data.get('lease_duration_months', 11)} months
        - Rent Due Day: {data.get('rent_due_day', 1)}st of each month
        - Maintenance Responsibility: {maintenance}
        - Notice Period: {data.get('notice_period_days', 30)} days
        - Jurisdiction: {data.get('jurisdiction', 'Karnataka')}, India

        Generate all clauses:
        1. Title and Date
        2. Parties
        3. Recitals
        4. Definitions
        5. Demise of Premises
        6. Term of Lease
        7. Rent and Payment Terms
        8. Security Deposit
        9. Use of Premises
        10. Maintenance and Repairs
        11. Utilities and Services
        12. Alterations and Improvements
        13. Sub-letting and Assignment
        14. Right of Entry by Landlord
        15. Default and Remedies
        16. Termination and Notice
        17. Vacating the Premises
        18. Dispute Resolution (Arbitration)
        19. Governing Law
        20. Jurisdiction
        21. Registration Clause
        22. Signature Block and Witness

        Output complete professional legal text only. Number clauses hierarchically.
    """).strip()


def _build_service_agreement_prompt(data: dict) -> str:
    scope = data.get("project_scope") or "As described in the services section"
    deliverables = data.get("deliverables") or "As mutually agreed between parties"
    end = data.get("end_date") or "Until completion of services"
    ip = data.get("ip_ownership") or "Client"
    return textwrap.dedent(f"""
        You are a senior Indian legal expert. Draft a complete, professional Service Agreement
        compliant with the Indian Contract Act, 1872.

        PARTIES:
        Client: {data.get('client_name', '')}, {data.get('client_address', '')}
        Service Provider: {data.get('service_provider_name', '')}, {data.get('service_provider_address', '')}

        SERVICE DETAILS:
        - Nature of Services: {data.get('services_description', '')}
        - Project Scope: {scope}
        - Key Deliverables: {deliverables}
        - Commencement Date: {data.get('start_date', '')}
        - Expected Completion: {end}
        - Total Fees: Rs. {float(data.get('total_fees', 0)):,.2f}
        - Payment Schedule: {data.get('payment_schedule', 'Monthly')}
        - Payment Terms: {data.get('payment_terms_days', 30)} days from invoice
        - Intellectual Property: Owned by {ip}
        - Notice Period for Termination: {data.get('notice_period_days', 30)} days
        - Jurisdiction: {data.get('jurisdiction', 'Maharashtra')}, India

        Generate all clauses:
        1. Title and Date
        2. Parties
        3. Recitals
        4. Definitions
        5. Scope of Services
        6. Service Standards and Timelines
        7. Fees and Payment Terms
        8. GST and Taxes
        9. Expenses and Reimbursements
        10. Intellectual Property Rights
        11. Confidentiality
        12. Non-Solicitation
        13. Representations and Warranties
        14. Limitation of Liability
        15. Indemnification
        16. Term and Termination
        17. Force Majeure
        18. Dispute Resolution (Arbitration under Arbitration and Conciliation Act, 1996)
        19. Governing Law
        20. Jurisdiction
        21. Entire Agreement
        22. Signature Block

        Output complete professional legal text only. Number clauses hierarchically.
    """).strip()


def _build_partnership_prompt(data: dict) -> str:
    partners_str = "\n".join([
        f"  Partner {i+1}: {p.get('name', '')}, Address: {p.get('address', '')}, "
        f"Share: {p.get('share_percentage', 0)}%, Contribution: {p.get('contribution', '')}"
        for i, p in enumerate(data.get("partners", []))
    ])
    profit_ratio = data.get("profit_sharing_ratio") or "As per share percentages"
    management = data.get("management_rights") or "All partners have equal management rights"
    banking = data.get("banking_arrangements") or "Joint bank account requiring two signatures"
    dissolution = data.get("dissolution_terms") or "By mutual consent or court order"

    return textwrap.dedent(f"""
        You are a senior Indian legal expert. Draft a complete, professional Deed of Partnership
        compliant with the Indian Partnership Act, 1932, suitable for registration with the
        Registrar of Firms.

        FIRM DETAILS:
        - Firm Name: {data.get('firm_name', '')}
        - Principal Place of Business: {data.get('business_address', '')}
        - Nature of Business: {data.get('business_description', '')}
        - Date of Commencement: {data.get('commencement_date', '')}
        - Jurisdiction: {data.get('jurisdiction', 'Maharashtra')}, India

        PARTNERS:
{partners_str}

        PARTNERSHIP TERMS:
        - Profit and Loss Sharing Ratio: {profit_ratio}
        - Management Rights: {management}
        - Banking Arrangements: {banking}
        - Dissolution Terms: {dissolution}

        Generate all clauses:
        1. Title and Date
        2. Parties (Partners)
        3. Recitals
        4. Definitions
        5. Name and Nature of Business
        6. Principal Place of Business
        7. Commencement and Duration
        8. Capital Contributions
        9. Profit and Loss Sharing
        10. Management and Decision Making
        11. Partner Duties and Obligations
        12. Remuneration of Partners
        13. Accounts and Audit
        14. Bank Account Operations
        15. Admission of New Partners
        16. Retirement and Expulsion of Partners
        17. Death or Insolvency of a Partner
        18. Non-Competition
        19. Dissolution and Winding Up
        20. Dispute Resolution (Arbitration under Arbitration and Conciliation Act, 1996)
        21. Governing Law
        22. Jurisdiction
        23. Registration Clause (Registrar of Firms)
        24. Signature Block and Witnesses

        Output complete professional legal text only. Number clauses hierarchically.
    """).strip()


# ── Prompt dispatcher ──────────────────────────────────────────────────────────

PROMPT_BUILDERS = {
    "employment_contract":   _build_employment_prompt,
    "nda":                   _build_nda_prompt,
    "lease_agreement":       _build_lease_prompt,
    "service_agreement":     _build_service_agreement_prompt,
    "partnership_agreement": _build_partnership_prompt,
}

DOCUMENT_TITLES = {
    "employment_contract":   "Employment Contract",
    "nda":                   "Non-Disclosure Agreement (NDA)",
    "lease_agreement":       "Lease / Rental Agreement",
    "service_agreement":     "Service Agreement",
    "partnership_agreement": "Deed of Partnership",
}


# ── Main public function ───────────────────────────────────────────────────────

async def generate_document_text(document_type: str, form_data: dict) -> Dict[str, Any]:
    """
    Generate legal document text using Gemini-2.5-flash.
    Returns: { document_title, document_type, content, word_count, char_count }
    """
    builder = PROMPT_BUILDERS.get(document_type)
    if not builder:
        raise ValueError(f"Unsupported document type: '{document_type}'")

    prompt = builder(form_data)
    model = _get_model()

    try:
        response = model.generate_content(prompt)
    except Exception as e:
        raise RuntimeError(f"Gemini API call failed: {str(e)}")

    # Extract text safely across API versions
    content = ""
    if hasattr(response, "text") and response.text:
        content = response.text.strip()
    elif hasattr(response, "candidates") and response.candidates:
        candidate = response.candidates[0]
        if hasattr(candidate, "content") and candidate.content:
            parts = candidate.content.parts
            content = "".join(p.text for p in parts if hasattr(p, "text")).strip()

    if not content:
        raise RuntimeError(
            "Gemini returned an empty response. "
            "This may be due to safety filters or an invalid API key. Please try again."
        )

    return {
        "document_title": DOCUMENT_TITLES.get(document_type, "Legal Document"),
        "document_type":  document_type,
        "content":        content,
        "word_count":     len(content.split()),
        "char_count":     len(content),
    }
