from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from core.models import CompanyActivity
from customers.models import CustomerProfile
from distributors.models import DistributorProfile
from enquiries.models import Enquiry
from products.models import Product, ProductCategory
from services.models import HealthcareService


class AlbertDavidPIMSTests(TestCase):
    def setUp(self):
        self.category = ProductCategory.objects.create(
            name="IV Fluids", description="Sterile solutions", icon="bi-droplet"
        )
        self.product = Product.objects.create(
            category=self.category,
            name="Normal Saline Test",
            code="AD-TST-001",
            dosage_form="injection",
            composition="Sodium Chloride 0.9%",
            strength="0.9% w/v",
            pack_size="500 mL",
            description="Test sterile infusion solution.",
            is_featured=True,
            is_active=True,
        )
        self.service = HealthcareService.objects.create(
            title="QA Testing Service",
            service_type="quality",
            short_description="Quality testing support.",
            description="Full analytical quality assurance description.",
        )
        self.activity = CompanyActivity.objects.create(
            title="Test Quality Audit",
            category="research",
            summary="Audit summary text.",
            content="Detailed audit content.",
            event_date=date(2026, 12, 1),
        )
        self.approved_distributor_record = DistributorProfile.objects.create(
            company_name="Approved Pharma Dist",
            contact_person="Ravi Kumar",
            email="approved@example.com",
            phone="+91 90000 00001",
            license_number="DL-TEST-001",
            region="East",
            city="Kolkata",
            state="West Bengal",
            status="approved",
        )
        self.pending_distributor_record = DistributorProfile.objects.create(
            company_name="Pending Pharma Dist",
            contact_person="Anita Shah",
            email="pending@example.com",
            phone="+91 90000 00002",
            license_number="DL-TEST-002",
            region="West",
            city="Surat",
            state="Gujarat",
            status="pending",
        )

        # Users (runtime test-only fixtures)
        self.customer_user = User.objects.create_user(
            username="cust_test",
            email="cust@example.com",
            password="StrongTestPassword!9",
            first_name="Priya",
        )
        CustomerProfile.objects.create(user=self.customer_user, full_name="Priya Patel")

        self.distributor_user = User.objects.create_user(
            username="dist_test",
            email="dist@example.com",
            password="StrongTestPassword!9",
        )
        self.approved_distributor_record.user = self.distributor_user
        self.approved_distributor_record.save()

        self.staff_user = User.objects.create_user(
            username="admin_test",
            email="admin@example.com",
            password="StrongTestPassword!9",
            is_staff=True,
        )

    def test_public_pages_load_successfully(self):
        urls = [
            reverse("core:home"),
            reverse("core:about"),
            reverse("core:activities"),
            reverse("core:activity_detail", args=[self.activity.slug]),
            reverse("core:contact"),
            reverse("products:list"),
            reverse("products:detail", args=[self.product.slug]),
            reverse("services:list"),
            reverse("services:detail", args=[self.service.slug]),
            reverse("distributors:info"),
            reverse("enquiries:create"),
            reverse("login"),
            reverse("customers:register"),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"Failed for URL: {url}")
            # Verify responsive viewport meta tag is rendered via base.html
            self.assertContains(response, 'name="viewport"')

    def test_product_search_and_filter(self):
        response = self.client.get(reverse("products:list"), {"q": "Saline"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)

        empty_response = self.client.get(reverse("products:list"), {"q": "NoSuchMedicineXYZ"})
        self.assertContains(empty_response, "No matching products found")

        cat_response = self.client.get(reverse("products:list"), {"category": self.category.slug})
        self.assertContains(cat_response, self.product.name)

    def test_distributor_directory_shows_only_approved(self):
        response = self.client.get(reverse("distributors:info"))
        self.assertContains(response, "Approved Pharma Dist")
        self.assertNotContains(response, "Pending Pharma Dist")

    def test_enquiry_submission_success_and_validation_errors(self):
        # Invalid submission
        bad_response = self.client.post(
            reverse("enquiries:create"),
            {
                "full_name": "",
                "email": "not-an-email",
                "phone": "abc!!!",
                "enquiry_type": "product",
                "subject": "",
                "message": "short",
            },
        )
        self.assertEqual(bad_response.status_code, 200)
        self.assertEqual(Enquiry.objects.count(), 0)
        self.assertContains(bad_response, "valid phone number")
        self.assertContains(bad_response, "at least 15 characters")

        # Valid submission
        good_response = self.client.post(
            reverse("enquiries:create"),
            {
                "full_name": "Dr. Mehta",
                "email": "mehta@example.com",
                "phone": "+91 98765 43210",
                "organization": "City Hospital",
                "enquiry_type": "product",
                "product": self.product.pk,
                "subject": "Dosage datasheet request",
                "message": "Please share the detailed datasheet and pack options for Normal Saline.",
            },
        )
        self.assertRedirects(good_response, reverse("enquiries:success"))
        self.assertEqual(Enquiry.objects.count(), 1)
        success_page = self.client.get(reverse("enquiries:success"))
        self.assertContains(success_page, "Reference ID")

    def test_permission_and_access_controls(self):
        # Anonymous users redirected to login
        for protected_url in [
            reverse("customers:portal"),
            reverse("distributors:portal"),
            reverse("administration:dashboard"),
        ]:
            resp = self.client.get(protected_url)
            self.assertEqual(resp.status_code, 302)
            self.assertIn(reverse("login"), resp.url)

        # Customer can access customer portal, NOT distributor portal or admin dashboard
        self.client.force_login(self.customer_user)
        self.assertEqual(self.client.get(reverse("customers:portal")).status_code, 200)
        self.assertEqual(self.client.get(reverse("distributors:portal")).status_code, 403)
        self.assertEqual(self.client.get(reverse("administration:dashboard")).status_code, 403)

        # Approved distributor can access distributor portal, NOT admin dashboard
        self.client.force_login(self.distributor_user)
        self.assertEqual(self.client.get(reverse("distributors:portal")).status_code, 200)
        self.assertEqual(self.client.get(reverse("administration:dashboard")).status_code, 403)

        # Staff user can access admin dashboard and update enquiry status
        enquiry = Enquiry.objects.create(
            full_name="Test Buyer",
            email="cust@example.com",
            enquiry_type="general",
            subject="Need info",
            message="This is a valid enquiry message with enough length.",
        )
        self.client.force_login(self.staff_user)
        dash_resp = self.client.get(reverse("administration:dashboard"))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, "Need info")

        update_resp = self.client.post(
            reverse("administration:update_enquiry_status", args=[enquiry.pk]),
            {"status": "resolved"},
        )
        self.assertRedirects(update_resp, reverse("administration:dashboard"))
        enquiry.refresh_from_db()
        self.assertEqual(enquiry.status, "resolved")

    def test_customer_registration_and_duplicate_email_validation(self):
        # Duplicate email rejected
        dup_resp = self.client.post(
            reverse("customers:register"),
            {
                "username": "new_user_1",
                "first_name": "Test",
                "last_name": "User",
                "email": "cust@example.com",
                "password1": "ComplexPass!1234",
                "password2": "ComplexPass!1234",
            },
        )
        self.assertEqual(dup_resp.status_code, 200)
        self.assertContains(dup_resp, "already exists")

        # Valid registration redirects to customer portal
        ok_resp = self.client.post(
            reverse("customers:register"),
            {
                "username": "new_user_2",
                "first_name": "Asha",
                "last_name": "Verma",
                "email": "asha.verma@example.com",
                "phone": "+91 98765 00000",
                "password1": "ComplexPass!1234",
                "password2": "ComplexPass!1234",
            },
        )
        self.assertRedirects(ok_resp, reverse("customers:portal"))
        self.assertTrue(CustomerProfile.objects.filter(user__username="new_user_2").exists())

    def test_missing_product_returns_404(self):
        response = self.client.get(reverse("products:detail", args=["does-not-exist"]))
        self.assertEqual(response.status_code, 404)

    def test_non_staff_cannot_update_enquiry_status(self):
        enquiry = Enquiry.objects.create(
            full_name="Test Sender",
            email="sender@example.com",
            enquiry_type="general",
            subject="Status guard test",
            message="Checking that regular customers cannot modify enquiry status.",
        )
        self.client.force_login(self.customer_user)
        resp = self.client.post(
            reverse("administration:update_enquiry_status", args=[enquiry.pk]),
            {"status": "resolved"},
        )
        self.assertEqual(resp.status_code, 403)
        enquiry.refresh_from_db()
        self.assertEqual(enquiry.status, "new")

    def test_week2_navigation_and_public_ctas(self):
        # Verify reusable navbar links to all Week 2 public pages
        home = self.client.get(reverse("core:home"))
        self.assertEqual(home.status_code, 200)
        for nav_url in [
            reverse("core:home"),
            reverse("core:about"),
            reverse("products:list"),
            reverse("services:list"),
            reverse("core:activities"),
            reverse("distributors:info"),
            reverse("core:contact"),
        ]:
            self.assertContains(home, f'href="{nav_url}"')

        # Verify every Week 2 public page includes CTAs to products and enquiries
        for page_name in ["core:home", "core:about", "core:activities", "core:contact", "services:list"]:
            resp = self.client.get(reverse(page_name))
            self.assertEqual(resp.status_code, 200, f"Failed: {page_name}")
            self.assertContains(resp, reverse("products:list"))
            self.assertContains(resp, reverse("enquiries:create"))
            self.assertContains(resp, "footer-ad")

    def test_week2_filters_and_unpublished_hidden(self):
        hidden_activity = CompanyActivity.objects.create(
            title="Draft Secret Event",
            category="news",
            summary="Should not be public.",
            content="Internal draft content.",
            event_date=date(2026, 12, 2),
            is_published=False,
        )
        inactive_service = HealthcareService.objects.create(
            title="Retired Service Item",
            service_type="supply",
            short_description="Should not be public.",
            description="Inactive service record.",
            is_active=False,
        )

        # Activities filter + invalid category handled safely + draft hidden
        act_list = self.client.get(reverse("core:activities"), {"category": "research"})
        self.assertContains(act_list, self.activity.title)
        self.assertNotContains(act_list, hidden_activity.title)
        self.assertEqual(
            self.client.get(reverse("core:activities"), {"category": "invalid"}).status_code, 200
        )
        self.assertEqual(
            self.client.get(reverse("core:activity_detail", args=[hidden_activity.slug])).status_code,
            404,
        )

        # Services filter + invalid type handled safely + inactive hidden
        svc_list = self.client.get(reverse("services:list"), {"type": "quality"})
        self.assertContains(svc_list, self.service.title)
        self.assertNotContains(svc_list, inactive_service.title)
        self.assertEqual(
            self.client.get(reverse("services:list"), {"type": "invalid"}).status_code, 200
        )
        self.assertEqual(
            self.client.get(reverse("services:detail", args=[inactive_service.slug])).status_code,
            404,
        )

    def test_week2_about_and_activity_detail_context(self):
        about_resp = self.client.get(reverse("core:about"))
        self.assertEqual(about_resp.status_code, 200)
        self.assertIn("stats", about_resp.context)
        self.assertEqual(about_resp.context["stats"]["product_count"], 1)

        second_activity = CompanyActivity.objects.create(
            title="Second Public Activity",
            category="event",
            summary="Second summary.",
            content="Second content.",
            event_date=date(2026, 12, 10),
        )
        detail_resp = self.client.get(reverse("core:activity_detail", args=[self.activity.slug]))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, second_activity.title)

