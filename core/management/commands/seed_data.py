from datetime import date

from django.core.management.base import BaseCommand

from core.models import CompanyActivity
from distributors.models import DistributorProfile
from products.models import Product, ProductCategory
from services.models import HealthcareService


class Command(BaseCommand):
    help = "Populate sample non-credential pharmaceutical data for local development."

    def handle(self, *args, **options):
        categories_data = [
            ("IV Fluids & Parenterals", "bi-droplet-fill", "Sterile large and small volume parenteral solutions."),
            ("Anti-Infectives", "bi-shield-plus", "Targeted antibacterial and anti-infective formulations."),
            ("Gastroenterology", "bi-capsule", "Formulations supporting digestive health and recovery."),
            ("Nutraceuticals & Vitamins", "bi-heart-pulse", "Daily nutritional and vitamin supplementation."),
        ]
        categories = {}
        for name, icon, desc in categories_data:
            cat, _ = ProductCategory.objects.get_or_create(
                name=name,
                defaults={"icon": icon, "description": desc},
            )
            categories[name] = cat

        products_data = [
            {
                "code": "AD-IV-101",
                "name": "Normal Saline Infusion 0.9%",
                "category": categories["IV Fluids & Parenterals"],
                "dosage_form": "injection",
                "composition": "Sodium Chloride IP 0.9% w/v",
                "strength": "0.9% w/v",
                "pack_size": "500 mL FFS Bottle",
                "description": "Isotonic sterile intravenous infusion used for fluid and electrolyte replacement in clinical care.",
                "indications": "Dehydration, hypovolemia, and intravenous medication dilution.",
                "is_prescription_only": True,
                "is_featured": True,
            },
            {
                "code": "AD-IV-102",
                "name": "Ringer Lactate Infusion",
                "category": categories["IV Fluids & Parenterals"],
                "dosage_form": "injection",
                "composition": "Sodium Lactate, Sodium Chloride, Potassium Chloride, Calcium Chloride IP",
                "strength": "Balanced Electrolyte",
                "pack_size": "500 mL Bottle",
                "description": "Balanced crystalloid solution formulated to restore physiological electrolyte balance.",
                "indications": "Surgical fluid management, acute fluid loss, and electrolyte restoration.",
                "is_prescription_only": True,
                "is_featured": True,
            },
            {
                "code": "AD-AI-201",
                "name": "Alcefix 500",
                "category": categories["Anti-Infectives"],
                "dosage_form": "tablet",
                "composition": "Cefuroxime Axetil IP equivalent to Cefuroxime 500 mg",
                "strength": "500 mg",
                "pack_size": "10 Tablets / Strip",
                "description": "Broad-spectrum second-generation cephalosporin antibiotic film-coated tablet.",
                "indications": "Susceptible respiratory tract, urinary tract, and skin infections.",
                "is_prescription_only": True,
                "is_featured": True,
            },
            {
                "code": "AD-GE-301",
                "name": "Alpantop DSR",
                "category": categories["Gastroenterology"],
                "dosage_form": "capsule",
                "composition": "Pantoprazole Sodium 40 mg + Domperidone 30 mg SR",
                "strength": "40 mg / 30 mg",
                "pack_size": "10 Capsules / Strip",
                "description": "Dual-action sustained-release formulation for acid suppression and gastric motility support.",
                "indications": "GERD, acidity, and associated nausea or bloating.",
                "is_prescription_only": True,
                "is_featured": True,
            },
            {
                "code": "AD-NV-401",
                "name": "Aldavit Multi-Care Syrup",
                "category": categories["Nutraceuticals & Vitamins"],
                "dosage_form": "syrup",
                "composition": "Multivitamins, Minerals & L-Lysine Oral Suspension",
                "strength": "Balanced Daily Formula",
                "pack_size": "200 mL Bottle",
                "description": "Palatable nutritional syrup supporting everyday energy metabolism and immune wellness.",
                "indications": "General nutritional supplementation and recovery support.",
                "is_prescription_only": False,
                "is_featured": True,
            },
            {
                "code": "AD-NV-402",
                "name": "CalciDavid D3 Drops",
                "category": categories["Nutraceuticals & Vitamins"],
                "dosage_form": "drops",
                "composition": "Cholecalciferol (Vitamin D3) Oral Drops",
                "strength": "800 IU / mL",
                "pack_size": "30 mL Dropper Bottle",
                "description": "Measured liquid Vitamin D3 supplement designed for accurate dosing.",
                "indications": "Vitamin D supplementation under clinical guidance.",
                "is_prescription_only": False,
                "is_featured": False,
            },
        ]
        for data in products_data:
            Product.objects.get_or_create(code=data["code"], defaults=data)

        services_data = [
            {
                "title": "Sterile Parenteral Manufacturing",
                "service_type": "manufacturing",
                "icon": "bi-hospital",
                "short_description": "Automated Form-Fill-Seal (FFS) production lines maintaining strict sterile manufacturing standards.",
                "description": "Our sterile manufacturing facilities follow stringent GMP protocols, ensuring batch-to-batch purity, precision fill volumes, and reliable hospital supply.",
                "display_order": 1,
            },
            {
                "title": "Analytical Quality Assurance",
                "service_type": "quality",
                "icon": "bi-clipboard2-check",
                "short_description": "Comprehensive microbiological and chemical testing at every stage of production.",
                "description": "Dedicated QA and QC laboratories validate raw materials, in-process samples, stability profiles, and finished formulations before release.",
                "display_order": 2,
            },
            {
                "title": "Hospital & Cold-Chain Distribution",
                "service_type": "supply",
                "icon": "bi-truck",
                "short_description": "Timely pan-regional delivery network supporting hospitals, clinics, and authorized pharmacies.",
                "description": "Structured logistics operations coordinate inventory replenishment and safe handling across regional distributor hubs.",
                "display_order": 3,
            },
            {
                "title": "Medical Information Desk",
                "service_type": "medical",
                "icon": "bi-headset",
                "short_description": "Responsive product documentation and technical support for healthcare professionals.",
                "description": "Healthcare practitioners and institutional buyers can request formulation specifications, storage guidance, and product datasheets through our enquiry portal.",
                "display_order": 4,
            },
        ]
        for data in services_data:
            HealthcareService.objects.get_or_create(title=data["title"], defaults=data)

        activities_data = [
            {
                "title": "Quality Compliance & GMP Audit Completed",
                "category": "research",
                "summary": "Manufacturing units successfully completed internal quality benchmark audits for sterile formulations.",
                "content": "Our quality assurance teams reviewed batch documentation, cleanroom monitoring logs, and automated inspection workflows to maintain consistent pharmaceutical standards.",
                "event_date": date(2026, 11, 18),
                "is_featured": True,
            },
            {
                "title": "Annual Regional Distributor Meet",
                "category": "event",
                "summary": "Distribution partners convened to review supply resilience and upcoming product launches.",
                "content": "Authorized distributors from East, West, North, and South zones participated in sessions covering inventory planning, regulatory documentation, and customer service goals.",
                "event_date": date(2026, 10, 29),
                "is_featured": True,
            },
            {
                "title": "Community Preventive Health Camp",
                "category": "csr",
                "summary": "Free general wellness screening and hydration awareness sessions conducted for local communities.",
                "content": "In collaboration with local healthcare volunteers, the outreach initiative shared practical health awareness resources and essential wellness guidance.",
                "event_date": date(2026, 9, 14),
                "is_featured": False,
            },
        ]
        for data in activities_data:
            CompanyActivity.objects.get_or_create(title=data["title"], defaults=data)

        distributors_data = [
            {
                "license_number": "DL-WB-2026-001",
                "company_name": "Eastern MedSupply Distributors",
                "contact_person": "A. Chatterjee",
                "email": "east-orders@example.com",
                "phone": "+91 33 4000 1101",
                "region": "East",
                "city": "Kolkata",
                "state": "West Bengal",
                "status": "approved",
            },
            {
                "license_number": "DL-GJ-2026-002",
                "company_name": "Western PharmaLink Agencies",
                "contact_person": "R. Patel",
                "email": "west-orders@example.com",
                "phone": "+91 79 4000 2202",
                "region": "West",
                "city": "Ahmedabad",
                "state": "Gujarat",
                "status": "approved",
            },
            {
                "license_number": "DL-MH-2026-003",
                "company_name": "Deccan Care Logistics",
                "contact_person": "S. Deshmukh",
                "email": "deccan-orders@example.com",
                "phone": "+91 22 4000 3303",
                "region": "West",
                "city": "Mumbai",
                "state": "Maharashtra",
                "status": "approved",
            },
            {
                "license_number": "DL-KA-2026-004",
                "company_name": "Southern Health Distributors",
                "contact_person": "K. Nair",
                "email": "south-orders@example.com",
                "phone": "+91 80 4000 4404",
                "region": "South",
                "city": "Bengaluru",
                "state": "Karnataka",
                "status": "pending",
            },
        ]
        for data in distributors_data:
            DistributorProfile.objects.get_or_create(
                license_number=data["license_number"], defaults=data
            )

        self.stdout.write(self.style.SUCCESS("Sample pharmaceutical data seeded successfully."))

