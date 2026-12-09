
from django.contrib.auth.models import User, Permission
from django.test import TestCase
from django.urls import reverse

from .models import Finding


class FindingTests(TestCase):

    def setUp(self):
        self.analyst = User.objects.create_user(
            username="analyst", password="TestPassword123!"
        )
        self.staff = User.objects.create_user(
            username="staff", password="TestPassword123!"
        )

        self.analyst.user_permissions.add(
            Permission.objects.get(codename="add_finding"),
            Permission.objects.get(codename="change_finding")
        )

        self.finding = Finding.objects.create(
            title="Missing MFA",
            description="MFA needs to be enabled.",
            severity="High",
            status="Open",
            assigned_to=self.staff
        )

    def test_valid_login(self):
        response = self.client.post(reverse("login"), {
            "username": "analyst",
            "password": "TestPassword123!"
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

    def test_invalid_login(self):
        self.assertFalse(self.client.login(
            username="analyst", password="incorrect"
        ))

    def test_unauthenticated_access(self):
        response = self.client.get(reverse("finding_list"))
        self.assertEqual(response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_dashboard(self):
        self.client.force_login(self.analyst)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["open_count"], 1)
        self.assertEqual(response.context["progress_count"], 0)
        self.assertEqual(response.context["resolved_count"], 0)


    def test_create_finding(self):
        self.client.force_login(self.analyst)
        response = self.client.post(reverse("finding_create"), {
            "title": "Outdated Software",
            "description": "Software needs to be updated.",
            "severity": "Medium",
            "status": "Open",
            "assigned_to": self.staff.pk
        })
        self.assertEqual(response.status_code, 302)
        finding = Finding.objects.get(title="Outdated Software")
        self.assertEqual(finding.assigned_to, self.staff)

    def test_change_assignment(self):
        self.client.force_login(self.analyst)
        response = self.client.post(
            reverse("finding_edit", args=[self.finding.pk]), {
                "title": self.finding.title,
                "description": self.finding.description,
                "severity": self.finding.severity,
                "status": self.finding.status,
                "assigned_to": self.analyst.pk
            }
        )
        self.assertEqual(response.status_code, 302)
        self.finding.refresh_from_db()
        self.assertEqual(self.finding.assigned_to, self.analyst)

    def test_update_assigned_finding(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("finding_edit", args=[self.finding.pk]), {
                "status": "Resolved",
                "title": "Unauthorized title change"
            }
        )
        self.assertEqual(response.status_code, 302)
        self.finding.refresh_from_db()
        self.assertEqual(self.finding.status, "Resolved")
        self.assertEqual(self.finding.title, "Missing MFA")

    def test_unauthorized_modification(self):
        other_user = User.objects.create_user(username="other")
        self.client.force_login(other_user)
        url = reverse("finding_edit", args=[self.finding.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        response = self.client.post(url, {"status": "Resolved"})
        self.assertEqual(response.status_code, 403)
        self.finding.refresh_from_db()
        self.assertEqual(self.finding.status, "Open")

    def test_unauthorized_creation(self):
        self.client.force_login(self.staff)
        response = self.client.post(reverse("finding_create"), {
            "title": "Unauthorized Finding",
            "description": "Test finding",
            "severity": "High",
            "status": "Open"
        })
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Finding.objects.count(), 1)

    def test_filter_findings(self):
        self.client.force_login(self.analyst)
        Finding.objects.create(
            title="Outdated Software",
            description="Update required.",
            severity="Low",
            status="Resolved"
        )
        response = self.client.get(reverse("finding_list"), {
            "severity": "High"
        })
        self.assertEqual(list(response.context["findings"]), [self.finding])

        response = self.client.get(reverse("finding_list"), {
            "status": "Open"
        })
        self.assertEqual(list(response.context["findings"]), [self.finding])

        response = self.client.get(reverse("finding_list"))
        self.assertEqual(len(response.context["findings"]), 2)

    def test_invalid_input(self):
        self.client.force_login(self.analyst)
        response = self.client.post(reverse("finding_create"), {
            "title": "",
            "description": "Test description",
            "severity": "Invalid",
            "status": "Open"
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.assertIn("severity", response.context["form"].errors)
        self.assertEqual(Finding.objects.count(), 1)

    def test_script_escaping(self):
        self.client.force_login(self.analyst)
        script = "<script>alert('test')</script>"
        self.finding.description = script
        self.finding.save()

        response = self.client.get(
            reverse("finding_edit", args=[self.finding.pk])
        )
        self.assertNotContains(response, script)
        self.assertContains(response, "&lt;script&gt;")

    def test_csrf_protection(self):
        from django.test import Client

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.staff)
        response = client.post(
            reverse("finding_edit", args=[self.finding.pk]),
            {"status": "Resolved"}
        )
        self.assertEqual(response.status_code, 403)
        self.finding.refresh_from_db()
        self.assertEqual(self.finding.status, "Open")
