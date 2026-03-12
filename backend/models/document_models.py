"""
Pydantic models for LegalEase document types.
All inputs are validated before processing.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal, List
from datetime import date


# ── Supported document types ───────────────────────────────────────────────────
DOCUMENT_TYPES = Literal[
    "employment_contract",
    "nda",
    "lease_agreement",
    "service_agreement",
    "partnership_agreement",
]


# ── Base request model ─────────────────────────────────────────────────────────
class DocumentBaseRequest(BaseModel):
    document_type: DOCUMENT_TYPES
    branding: Optional[dict] = Field(default_factory=dict)


# ── Employment Contract ────────────────────────────────────────────────────────
class EmploymentContractRequest(DocumentBaseRequest):
    document_type: Literal["employment_contract"] = "employment_contract"

    employer_name: str = Field(..., min_length=2, max_length=200)
    employer_address: str = Field(..., min_length=5, max_length=500)
    employee_name: str = Field(..., min_length=2, max_length=200)
    employee_address: str = Field(..., min_length=5, max_length=500)
    job_title: str = Field(..., min_length=2, max_length=200)
    department: Optional[str] = Field(default="", max_length=200)
    start_date: str = Field(..., description="Start date in DD/MM/YYYY format")
    monthly_salary: float = Field(..., gt=0)
    probation_period_months: int = Field(default=6, ge=0, le=24)
    notice_period_days: int = Field(default=30, ge=0, le=180)
    working_hours_per_week: int = Field(default=40, ge=1, le=80)
    place_of_work: str = Field(..., min_length=2, max_length=200)
    additional_benefits: Optional[str] = Field(default="", max_length=1000)
    non_compete_period_months: int = Field(default=12, ge=0, le=24)
    jurisdiction: str = Field(default="Maharashtra", max_length=100)


# ── NDA ───────────────────────────────────────────────────────────────────────
class NDARequest(DocumentBaseRequest):
    document_type: Literal["nda"] = "nda"

    disclosing_party_name: str = Field(..., min_length=2, max_length=200)
    disclosing_party_address: str = Field(..., min_length=5, max_length=500)
    receiving_party_name: str = Field(..., min_length=2, max_length=200)
    receiving_party_address: str = Field(..., min_length=5, max_length=500)
    purpose: str = Field(..., min_length=10, max_length=1000)
    effective_date: str = Field(..., description="Date in DD/MM/YYYY format")
    duration_years: int = Field(default=2, ge=1, le=10)
    confidential_information_description: str = Field(..., min_length=10, max_length=2000)
    exclusions: Optional[str] = Field(default="", max_length=1000)
    jurisdiction: str = Field(default="Delhi", max_length=100)


# ── Lease Agreement ────────────────────────────────────────────────────────────
class LeaseAgreementRequest(DocumentBaseRequest):
    document_type: Literal["lease_agreement"] = "lease_agreement"

    landlord_name: str = Field(..., min_length=2, max_length=200)
    landlord_address: str = Field(..., min_length=5, max_length=500)
    tenant_name: str = Field(..., min_length=2, max_length=200)
    tenant_address: str = Field(..., min_length=5, max_length=500)
    property_address: str = Field(..., min_length=5, max_length=500)
    property_description: str = Field(..., min_length=10, max_length=1000)
    monthly_rent: float = Field(..., gt=0)
    security_deposit: float = Field(..., ge=0)
    lease_start_date: str = Field(..., description="Date in DD/MM/YYYY format")
    lease_duration_months: int = Field(default=11, ge=1, le=120)
    rent_due_day: int = Field(default=1, ge=1, le=31)
    maintenance_responsibility: Optional[str] = Field(default="Tenant for minor repairs, Landlord for major repairs", max_length=500)
    permitted_use: Optional[str] = Field(default="Residential", max_length=200)
    notice_period_days: int = Field(default=30, ge=0, le=180)
    jurisdiction: str = Field(default="Karnataka", max_length=100)


# ── Service Agreement ──────────────────────────────────────────────────────────
class ServiceAgreementRequest(DocumentBaseRequest):
    document_type: Literal["service_agreement"] = "service_agreement"

    client_name: str = Field(..., min_length=2, max_length=200)
    client_address: str = Field(..., min_length=5, max_length=500)
    service_provider_name: str = Field(..., min_length=2, max_length=200)
    service_provider_address: str = Field(..., min_length=5, max_length=500)
    services_description: str = Field(..., min_length=10, max_length=2000)
    project_scope: Optional[str] = Field(default="", max_length=2000)
    start_date: str = Field(..., description="Date in DD/MM/YYYY format")
    end_date: Optional[str] = Field(default="", description="Date in DD/MM/YYYY format")
    total_fees: float = Field(..., gt=0)
    payment_schedule: str = Field(default="Monthly", max_length=500)
    payment_terms_days: int = Field(default=30, ge=0, le=90)
    deliverables: Optional[str] = Field(default="", max_length=2000)
    ip_ownership: Optional[str] = Field(default="Client", max_length=200)
    notice_period_days: int = Field(default=30, ge=0, le=180)
    jurisdiction: str = Field(default="Maharashtra", max_length=100)


# ── Partnership Agreement ──────────────────────────────────────────────────────
class PartnershipAgreementRequest(DocumentBaseRequest):
    document_type: Literal["partnership_agreement"] = "partnership_agreement"

    firm_name: str = Field(..., min_length=2, max_length=200)
    business_address: str = Field(..., min_length=5, max_length=500)
    business_description: str = Field(..., min_length=10, max_length=2000)
    partners: List[dict] = Field(
        ...,
        description="List of partner dicts with keys: name, address, share_percentage, contribution"
    )
    commencement_date: str = Field(..., description="Date in DD/MM/YYYY format")
    profit_sharing_ratio: Optional[str] = Field(default="", max_length=500)
    management_rights: Optional[str] = Field(default="All partners have equal management rights", max_length=1000)
    banking_arrangements: Optional[str] = Field(default="Joint bank account requiring two signatures", max_length=500)
    dissolution_terms: Optional[str] = Field(default="", max_length=1000)
    jurisdiction: str = Field(default="Maharashtra", max_length=100)

    @field_validator("partners")
    @classmethod
    def validate_partners(cls, v):
        if len(v) < 2:
            raise ValueError("At least 2 partners are required")
        total_share = sum(float(p.get("share_percentage", 0)) for p in v)
        if abs(total_share - 100) > 0.01:
            raise ValueError(f"Partner shares must total 100%. Current total: {total_share}%")
        return v


# ── Generic document request (union) ──────────────────────────────────────────
class GenericDocumentRequest(BaseModel):
    """Used by the generate-document endpoint to accept any document type."""
    document_type: DOCUMENT_TYPES
    form_data: dict
    branding: Optional[dict] = Field(default_factory=dict)


# ── Preview / Export Request ───────────────────────────────────────────────────
class PreviewRequest(BaseModel):
    content: str = Field(..., min_length=10)
    document_title: Optional[str] = Field(default="Legal Document")

class ExportRequest(BaseModel):
    content: str = Field(..., min_length=10)
    document_title: Optional[str] = Field(default="Legal Document")
    format: Optional[Literal["pdf", "docx", "txt"]] = "pdf"


# ── Document Types metadata ────────────────────────────────────────────────────
DOCUMENT_TYPE_METADATA = {
    "employment_contract": {
        "label": "Employment Contract",
        "description": "Formal agreement between employer and employee defining terms of employment under Indian labour laws.",
        "fields": [
            {"id": "employer_name", "label": "Employer / Company Name", "type": "text", "required": True},
            {"id": "employer_address", "label": "Employer Address", "type": "textarea", "required": True},
            {"id": "employee_name", "label": "Employee Full Name", "type": "text", "required": True},
            {"id": "employee_address", "label": "Employee Address", "type": "textarea", "required": True},
            {"id": "job_title", "label": "Job Title / Designation", "type": "text", "required": True},
            {"id": "department", "label": "Department", "type": "text", "required": False},
            {"id": "start_date", "label": "Start Date (DD/MM/YYYY)", "type": "text", "required": True},
            {"id": "monthly_salary", "label": "Monthly Salary (INR ₹)", "type": "number", "required": True},
            {"id": "probation_period_months", "label": "Probation Period (Months)", "type": "number", "required": False, "default": 6},
            {"id": "notice_period_days", "label": "Notice Period (Days)", "type": "number", "required": False, "default": 30},
            {"id": "working_hours_per_week", "label": "Working Hours per Week", "type": "number", "required": False, "default": 40},
            {"id": "place_of_work", "label": "Place of Work", "type": "text", "required": True},
            {"id": "additional_benefits", "label": "Additional Benefits (HRA, Bonus, etc.)", "type": "textarea", "required": False},
            {"id": "non_compete_period_months", "label": "Non-Compete Period (Months)", "type": "number", "required": False, "default": 12},
            {"id": "jurisdiction", "label": "Jurisdiction (State/City)", "type": "text", "required": False, "default": "Maharashtra"},
        ]
    },
    "nda": {
        "label": "NDA (Non-Disclosure Agreement)",
        "description": "Legally binding agreement to protect confidential information shared between parties in India.",
        "fields": [
            {"id": "disclosing_party_name", "label": "Disclosing Party Name", "type": "text", "required": True},
            {"id": "disclosing_party_address", "label": "Disclosing Party Address", "type": "textarea", "required": True},
            {"id": "receiving_party_name", "label": "Receiving Party Name", "type": "text", "required": True},
            {"id": "receiving_party_address", "label": "Receiving Party Address", "type": "textarea", "required": True},
            {"id": "purpose", "label": "Purpose of Disclosure", "type": "textarea", "required": True},
            {"id": "effective_date", "label": "Effective Date (DD/MM/YYYY)", "type": "text", "required": True},
            {"id": "duration_years", "label": "Duration (Years)", "type": "number", "required": False, "default": 2},
            {"id": "confidential_information_description", "label": "Description of Confidential Information", "type": "textarea", "required": True},
            {"id": "exclusions", "label": "Exclusions from Confidentiality", "type": "textarea", "required": False},
            {"id": "jurisdiction", "label": "Jurisdiction (State/City)", "type": "text", "required": False, "default": "Delhi"},
        ]
    },
    "lease_agreement": {
        "label": "Lease Agreement",
        "description": "Rental agreement between landlord and tenant compliant with Indian tenancy laws.",
        "fields": [
            {"id": "landlord_name", "label": "Landlord Full Name", "type": "text", "required": True},
            {"id": "landlord_address", "label": "Landlord Address", "type": "textarea", "required": True},
            {"id": "tenant_name", "label": "Tenant Full Name", "type": "text", "required": True},
            {"id": "tenant_address", "label": "Tenant Address", "type": "textarea", "required": True},
            {"id": "property_address", "label": "Property Address", "type": "textarea", "required": True},
            {"id": "property_description", "label": "Property Description", "type": "textarea", "required": True},
            {"id": "monthly_rent", "label": "Monthly Rent (INR ₹)", "type": "number", "required": True},
            {"id": "security_deposit", "label": "Security Deposit (INR ₹)", "type": "number", "required": True},
            {"id": "lease_start_date", "label": "Lease Start Date (DD/MM/YYYY)", "type": "text", "required": True},
            {"id": "lease_duration_months", "label": "Lease Duration (Months)", "type": "number", "required": False, "default": 11},
            {"id": "rent_due_day", "label": "Rent Due Day of Month", "type": "number", "required": False, "default": 1},
            {"id": "maintenance_responsibility", "label": "Maintenance Responsibility", "type": "textarea", "required": False},
            {"id": "permitted_use", "label": "Permitted Use of Property", "type": "text", "required": False, "default": "Residential"},
            {"id": "notice_period_days", "label": "Notice Period (Days)", "type": "number", "required": False, "default": 30},
            {"id": "jurisdiction", "label": "Jurisdiction (State/City)", "type": "text", "required": False, "default": "Karnataka"},
        ]
    },
    "service_agreement": {
        "label": "Service Agreement",
        "description": "Professional services contract defining scope, fees, and obligations under Indian commercial law.",
        "fields": [
            {"id": "client_name", "label": "Client Name", "type": "text", "required": True},
            {"id": "client_address", "label": "Client Address", "type": "textarea", "required": True},
            {"id": "service_provider_name", "label": "Service Provider Name", "type": "text", "required": True},
            {"id": "service_provider_address", "label": "Service Provider Address", "type": "textarea", "required": True},
            {"id": "services_description", "label": "Description of Services", "type": "textarea", "required": True},
            {"id": "project_scope", "label": "Project Scope / Deliverables", "type": "textarea", "required": False},
            {"id": "start_date", "label": "Start Date (DD/MM/YYYY)", "type": "text", "required": True},
            {"id": "end_date", "label": "End Date (DD/MM/YYYY)", "type": "text", "required": False},
            {"id": "total_fees", "label": "Total Fees (INR ₹)", "type": "number", "required": True},
            {"id": "payment_schedule", "label": "Payment Schedule", "type": "text", "required": False, "default": "Monthly"},
            {"id": "payment_terms_days", "label": "Payment Terms (Days)", "type": "number", "required": False, "default": 30},
            {"id": "deliverables", "label": "Key Deliverables", "type": "textarea", "required": False},
            {"id": "ip_ownership", "label": "IP Ownership", "type": "text", "required": False, "default": "Client"},
            {"id": "notice_period_days", "label": "Notice Period (Days)", "type": "number", "required": False, "default": 30},
            {"id": "jurisdiction", "label": "Jurisdiction (State/City)", "type": "text", "required": False, "default": "Maharashtra"},
        ]
    },
    "partnership_agreement": {
        "label": "Partnership Agreement",
        "description": "Formal deed of partnership registration under the Indian Partnership Act 1932.",
        "fields": [
            {"id": "firm_name", "label": "Firm / Business Name", "type": "text", "required": True},
            {"id": "business_address", "label": "Business Address", "type": "textarea", "required": True},
            {"id": "business_description", "label": "Nature of Business", "type": "textarea", "required": True},
            {"id": "partners", "label": "Partners (JSON list)", "type": "partners_dynamic", "required": True},
            {"id": "commencement_date", "label": "Commencement Date (DD/MM/YYYY)", "type": "text", "required": True},
            {"id": "profit_sharing_ratio", "label": "Profit/Loss Sharing Ratio", "type": "text", "required": False},
            {"id": "management_rights", "label": "Management Rights", "type": "textarea", "required": False},
            {"id": "banking_arrangements", "label": "Banking Arrangements", "type": "textarea", "required": False},
            {"id": "dissolution_terms", "label": "Dissolution Terms", "type": "textarea", "required": False},
            {"id": "jurisdiction", "label": "Jurisdiction (State/City)", "type": "text", "required": False, "default": "Maharashtra"},
        ]
    },
}
